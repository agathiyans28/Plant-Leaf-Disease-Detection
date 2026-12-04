"""Test setup, loaded by pytest before any test module imports the app.

The app refuses to start with the placeholder SECRET_KEY unless DEBUG is on.
Tests must not depend on a developer's backend/.env (CI and fresh clones have
none), so provide a test-only secret here. Real environment variables still win.
"""

import os

os.environ.setdefault("SECRET_KEY", "test-only-secret-key-not-used-in-production")
