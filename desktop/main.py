import sys
from aeris.distribution import application_lock, self_test


def main():
    args = sys.argv[1:]
    if args in (['--self-test'], ['--self-test-full'], ['--self-test-redesign-3']):
        try:
            if args == ['--self-test-redesign-3']:
                return self_test(full=True, redesign=True)
            return self_test(full=True) if args == ['--self-test-full'] else self_test()
        except Exception:
            return 1
    from aeris.terms import forget, require_acceptance
    if args == ['--forget-terms']:
        try:
            forget()
            return 0
        except OSError:
            return 1
    redesign = args in (['--redesign-3'], ['--redesign-3', '--configure-ai'])
    configure = args in (['--configure-ai'], ['--redesign-3', '--configure-ai'])
    if args and not (configure or redesign):
        return 2
    if redesign:
        from aeris.redesign3 import main as run_hub
    else:
        from aeris.experience import main as run_hub
    try:
        with application_lock() as acquired:
            if not acquired:
                from tkinter import messagebox
                messagebox.showinfo('Aeris', 'O Aeris já está aberto. Utilize a instância existente.')
                return 3
            if not require_acceptance():
                return 4
            run_hub(configure=configure)
    except (OSError, ValueError):
        from tkinter import messagebox
        messagebox.showerror('Aeris', 'Não foi possível iniciar o aplicativo.')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
