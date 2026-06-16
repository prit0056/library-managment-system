#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    # Auto-activate/re-execute using the virtual environment if it exists and we're not inside it
    base_dir = os.path.dirname(os.path.abspath(__file__))
    venv_python = os.path.join(base_dir, 'venv', 'Scripts', 'python.exe')
    if os.path.exists(venv_python) and 'venv' not in sys.executable:
        import subprocess
        # Using subprocess to run and then exit is highly reliable on Windows
        result = subprocess.run([venv_python] + sys.argv)
        sys.exit(result.returncode)

    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_system.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
