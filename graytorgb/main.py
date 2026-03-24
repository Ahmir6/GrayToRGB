from graytorgb.runtime import configure_python_runtime, configure_tcl_runtime, configure_tkdnd_runtime


configure_python_runtime()
configure_tcl_runtime()
configure_tkdnd_runtime()

from tkinterdnd2 import TkinterDnD

from graytorgb.gui import GrayToRGBApp


def main() -> None:
    root = TkinterDnD.Tk()
    GrayToRGBApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
