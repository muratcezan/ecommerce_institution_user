# Ecommerce Institution Service

A service layer that manages institution lifecycle for ecommerce applications.  
Provides creating, updating, verifying, authenticating, listing and deleting institutions, file upload integration, slug generation and email notifications. Written to be imported as a Python package and used inside Flask-based projects.

---

## Features

- Create, update, delete and verify institutions.
- Unique slug generation using human-friendly slugs.
- Password hashing and authentication helpers.
- Image upload integration via ImageUploadService.
- Verification emails via ecommerce_email package.
- SQLAlchemy-backed persistence using shared_db.db.

---

## Requirements

- Python 3.9+
- Flask
- SQLAlchemy
- python-slugify
- Werkzeug
- Git (for installing VCS dependencies)

VCS dependencies are hosted under github.com/muratcezan and declared in setup.py.

---

## Installation

1. Clone the repository or add as dependency

```bash
git clone git@github.com:muratcezan/ecommerce_institution_user.git
cd ecommerce_institution_user
```
