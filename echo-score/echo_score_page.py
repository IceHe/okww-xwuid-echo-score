"""Declared settings page for OK Script 3's minimal Qt runtime."""

from PySide6.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget

from ok import og


class EchoScorePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # Resolve the registered task, including after plugin reload, so the
        # page and OCR worker share the host's persisted configuration.
        tasks = og.task_manager.imported_scripts["echo-score"]["tasks"]
        self.settings_task = next(task for task in tasks
                                  if task.__class__.__name__ == "EchoScoreSettingsTask")
        from ok.ui.qt.kit.labels import Label
        from ok.ui.qt.tasks.config_form import ConfigForm

        self.name = "声骸评分"
        self.setObjectName("EchoScorePage")
        task = self.settings_task
        self.form = ConfigForm(task, task.config, task.default_config,
                               task.config_description, task.config_type)
        task._install_search_combo(self.form)
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(self.form)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 18, 28, 20)
        layout.setSpacing(16)
        layout.addWidget(Label(self.name, "display", self))
        layout.addWidget(Label(task.description, "secondary", self))
        layout.addWidget(scroll, 1)
