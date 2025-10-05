# services/users/institution_service.py

import os
from flask import url_for
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy import select
from slugify import slugify

from .model import Institution

# custom libs
from shared_db import db
from ecommerce_email import send_email
from image_upload_service import ImageUploadService

class InstitutionService:

    @staticmethod
    def _generate_unique_slug(name: str) -> str:
        """
        Belirtilen isim için benzersiz bir slug oluşturur.
        Aynı slug zaten varsa sonuna counter ekleyerek tekrar dener.
        """
        base_slug = slugify(name)
        slug = base_slug
        counter = 1

        while db.session.execute(
            select(Institution.id).where(Institution.slug == slug)
        ).scalar_one_or_none():
            slug = f"{base_slug}-{counter}"
            counter += 1

        return slug

    @staticmethod
    def create(
        data: dict,
        raw_password: str,
        logo_file=None,
        banner_file=None
    ) -> Institution:
        """
        Yeni bir Institution kaydı oluşturur, logo/banner yükler,
        commit eder ve doğrulama e-postası yollar. Hata durumunda
        DB ve filesystem rollback yapılır.
        """
        inst = None
        saved_paths: list[str] = []

        try:
            # 1) Aynı e-posta ile kayıt var mı?
            exists = (
                db.session
                .query(Institution.id)
                .filter_by(contact_email=data["contact_email"])
                .scalar()   # yoksa None, varsa id döner
            )

            if exists is not None:
                raise ValueError("Bu e-posta adresiyle zaten bir kurum kaydı var.")
            
            # 2) Model nesnesini oluştur
            inst = Institution(**data)
            inst.password_hash = generate_password_hash(raw_password)
            inst.slug = InstitutionService._generate_unique_slug(inst.name)

            # 3) Flush: ID oluşturmamız için
            db.session.add(inst)

            try:
                db.session.flush()
            except IntegrityError as e:
                raise ValueError("Kurum oluşturulamadı: veri bütünlüğü hatası.") from e

            # 4) Logo kaydet
            if logo_file and logo_file.filename:
                logo_path = ImageUploadService.save(logo_file, inst.id, "logo")
                inst.logo_image = logo_path
                saved_paths.append(logo_path)

            # 5) Banner kaydet
            if banner_file and banner_file.filename:
                banner_path = ImageUploadService.save(banner_file, inst.id, "banner")
                inst.banner_image = banner_path
                saved_paths.append(banner_path)

            # 6) Nihai commit
            db.session.commit()

            # 7) Doğrulama e-postası
            verify_link = url_for(
                "admin.verify_institution",
                inst_id=inst.id,
                _external=True
            )
            send_email(
                to=inst.contact_email,
                subject="Kurum Hesabınızı Doğrulayın",
                body=(
                    f"Merhaba {inst.name},\n\n"
                    f"Kurum hesabınızı aktifleştirmek için aşağıdaki linke tıklayın:\n"
                    f"{verify_link}\n\n"
                    "Teşekkürler."
                )
            )

            return inst

        except Exception:
            # Hata durumunda DB rollback
            db.rollback_session()

            # Kaydedilen dosyaları sil
            for path in saved_paths:
                try:
                    os.remove(path.lstrip("/"))
                except OSError:
                    pass

            # Hatanın üst katmana fırlatılması
            raise

    @staticmethod
    def delete(inst_id: str) -> bool:
        """
        ID ile Institution siler. Başarılıysa True, bulunamazsa False döner.
        """
        inst = Institution.query.get(inst_id)
        if not inst:
            return False

        db.session.delete(inst)
        try:
            db.session.commit()
            return True
        except IntegrityError:
            db.session.rollback()
            raise

    @staticmethod
    def get_by_slug(slug: str) -> Institution:
        """
        Slug’a göre Institution getirir. Bulamazsa NoResultFound fırlatır.
        """
        inst = Institution.query.filter_by(slug=slug).first()
        if not inst:
            raise NoResultFound(f"Slug '{slug}' ile eşleşen kurum bulunamadı.")
        return inst

    @staticmethod
    def authenticate(email: str, raw_password: str) -> Institution | None:
        """
        E-posta ve parola ile Institution oturum açma.
        Başarılıysa Institution, değilse None döner.
        """
        inst = Institution.query.filter_by(contact_email=email).first()
        if inst and check_password_hash(inst.password_hash, raw_password):
            return inst
        return None

    @staticmethod
    def set_password(inst_id: str, raw_password: str) -> Institution:
        """
        Verilen ID’ye sahip Institution’ın şifresini günceller.
        """
        inst = InstitutionService.get_by_id(inst_id)
        inst.password_hash = generate_password_hash(raw_password)
        db.session.commit()
        return inst

    @staticmethod
    def verify(inst_id: str) -> Institution:
        """
        Kurumu doğrular (is_verified=True).
        Bulunamazsa NoResultFound fırlatır.
        """
        inst = Institution.query.get(inst_id)
        if not inst:
            raise NoResultFound(f"{inst_id} id’li kurum bulunamadı.")

        if not inst.is_verified:
            inst.is_verified = True
            db.session.commit()

        return inst

    @staticmethod
    def get_by_id(inst_id: str) -> Institution:
        """
        ID’ye göre Institution getirir. Bulunamazsa NoResultFound fırlatır.
        """
        inst = Institution.query.get(inst_id)
        if not inst:
            raise NoResultFound(f"{inst_id} id’li kurum bulunamadı.")
        return inst

    @staticmethod
    def update(inst_id: str, files=None, **kwargs) -> Institution:
        """
        Kurum güncelleme. 'name' değişirse slug da yenilenir.
        Dosya yükleme (logo ve banner) de yapılır.
        """
        inst = InstitutionService.get_by_id(inst_id)

        # Eğer name değiştiyse slug güncelle
        if "name" in kwargs and kwargs["name"] != inst.name:
            new_name = kwargs.pop("name")
            inst.slug = InstitutionService._generate_unique_slug(new_name)
            inst.name = new_name

        # Normal alanları güncelle
        for attr, val in kwargs.items():
            if hasattr(inst, attr) and val is not None:
                setattr(inst, attr, val)

        # Dosya yükleme işlemleri
        if files:
            # Logo
            logo_file = files.get("logo_image")
            if logo_file and logo_file.filename:
                try:
                    logo_path = ImageUploadService.save(logo_file, inst_id, "logo")
                    inst.logo_image = logo_path
                except Exception as e:
                    raise ValueError(f"Logo yüklenemedi: {e}")

            # Banner
            banner_file = files.get("banner_image")
            if banner_file and banner_file.filename:
                try:
                    banner_path = ImageUploadService.save(banner_file, inst_id, "banner")
                    inst.banner_image = banner_path
                except Exception as e:
                    raise ValueError(f"Banner yüklenemedi: {e}")

        db.session.commit()
        return inst

    @staticmethod
    def block(inst_id: str) -> Institution:
        """
        Kurumu pasif (is_active=False) yapar.
        """
        return InstitutionService.update(inst_id, is_active=False)

    @staticmethod
    def unblock(inst_id: str) -> Institution:
        """
        Kurumu aktif (is_active=True) yapar.
        """
        return InstitutionService.update(inst_id, is_active=True)

    @staticmethod
    def list_all() -> list[Institution]:
        """
        Tüm kurumları oluşturulma zamanına göre sıralı döner.
        """
        return Institution.query.order_by(Institution.created_at.desc()).all()

    @staticmethod
    def update_logo(inst_id: str, logo_path: str) -> Institution:
        """
        Sadece logo yolunu günceller.
        """
        inst = InstitutionService.get_by_id(inst_id)
        inst.logo_image = logo_path
        db.session.commit()
        return inst
