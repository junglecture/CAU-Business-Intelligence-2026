"""Minimal stand-in for Streamlit so every dashboard page can be executed and checked without a browser.
It records calls and draws every figure (catching chart errors). It is NOT a replacement for running the real app."""
import types
from matplotlib.figure import Figure


class StopApp(Exception):
    pass


class Session(dict):
    __getattr__ = dict.__getitem__
    __setattr__ = dict.__setitem__


class _Ctx:
    def __init__(self, st):
        self._st = st

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __getattr__(self, name):
        return getattr(self._st, name)


class FakeSt(types.ModuleType):
    def __init__(self, answers=None, state=None, png_dir=None):
        super().__init__("streamlit")
        self.answers, self.calls, self.figs, self.metrics_shown = answers or {}, [], 0, {}
        self.session_state, self.png_dir = Session(state or {}), png_dir
        self.sidebar = _Ctx(self)

    def _rec(self, name, *a, **k):
        self.calls.append((name, a, k))

    def __getattr__(self, name):  # markdown, title, header, caption, error, warning, info, dataframe, ...
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *a, **k: self._rec(name, *a, **k)

    def stop(self):
        raise StopApp()

    def cache_resource(self, *a, **k):
        return a[0] if a and callable(a[0]) else (lambda f: f)

    cache_data = cache_resource

    def container(self, *a, **k):
        return _Ctx(self)

    expander = container

    def spinner(self, *a, **k):
        return _Ctx(self)

    def pyplot(self, fig, **k):
        assert isinstance(fig, Figure)
        fig.canvas.draw()
        self.figs += 1
        if self.png_dir:
            fig.savefig(f"{self.png_dir}/fig_{self.figs:02d}.png", bbox_inches="tight")
        self._rec("pyplot")

    def radio(self, label, options, **k):
        self._rec("radio", label)
        return self.answers.get(label, options[0])

    def slider(self, label, *a, key=None, **k):
        self._rec("slider", label)
        return self.session_state[key]

    def text_input(self, label, key=None, **k):
        return self.session_state.get(key, "")

    text_area = text_input

    def button(self, *a, **k):
        return False

    def columns(self, spec, **k):
        return [_Ctx(self) for _ in range(spec if isinstance(spec, int) else len(spec))]

    def tabs(self, names):
        return [_Ctx(self) for _ in names]

    def metric(self, label, value, delta=None, **k):
        self.metrics_shown[label] = (value, delta)

    def texts(self, *kinds):
        return [str(a[0]) for n, a, k in self.calls if n in kinds and a]
