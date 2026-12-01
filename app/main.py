from __future__ import annotations

import sys

from app.db.connection import get_db
from app.db.seed import seed_admin, seed_sample_data


def main() -> None:
    db = get_db()

    if "--cli" in sys.argv:
        from app.cli import run_cli

        run_cli(db)
        return

    db.init_schema()
    seed_admin(db)
    seed_sample_data(db)

    from app.ui.app_window import AppWindow

    app = AppWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
