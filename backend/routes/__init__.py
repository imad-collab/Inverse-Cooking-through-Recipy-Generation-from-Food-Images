from flask import Blueprint

routes_bp = Blueprint('routes', __name__)

from .api import api_bp

__all__ = ['api_bp']