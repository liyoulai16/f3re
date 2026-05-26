from enum import Enum, auto


class Phase(Enum):
    FOCUS = auto()
    SHORT_BREAK = auto()
    LONG_BREAK = auto()


class Mode(Enum):
    STANDARD = "标准模式"
    SHORT = "短时模式"
    LONG = "长时模式"


DURATIONS = {
    (Mode.STANDARD, Phase.FOCUS): 25 * 60,
    (Mode.STANDARD, Phase.SHORT_BREAK): 5 * 60,
    (Mode.STANDARD, Phase.LONG_BREAK): 15 * 60,
    (Mode.SHORT, Phase.FOCUS): 15 * 60,
    (Mode.SHORT, Phase.SHORT_BREAK): 3 * 60,
    (Mode.SHORT, Phase.LONG_BREAK): 10 * 60,
    (Mode.LONG, Phase.FOCUS): 45 * 60,
    (Mode.LONG, Phase.SHORT_BREAK): 10 * 60,
    (Mode.LONG, Phase.LONG_BREAK): 20 * 60,
}

FOCUS_SESSIONS_BEFORE_LONG_BREAK = 4

PHASE_COLORS = {
    Phase.FOCUS: "#E74C3C",
    Phase.SHORT_BREAK: "#27AE60",
    Phase.LONG_BREAK: "#2980B9",
}

PHASE_NAMES = {
    Phase.FOCUS: "专注",
    Phase.SHORT_BREAK: "短休息",
    Phase.LONG_BREAK: "长休息",
}
