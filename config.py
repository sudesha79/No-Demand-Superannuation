import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = 'your_secret_key_here'

    # Oracle connection string format:
    # oracle+cx_oracle://username:password@hostname:port/?service_name=your_service_name

    SQLALCHEMY_DATABASE_URI = (
        'oracle+oracledb://user:password@corpdb.baprpt.co.in:1528/?service_name='
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

