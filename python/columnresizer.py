"""
Copyright 2011 Aurélien Gâteau <agateau@kde.org>
License: BSD-3-Clause
"""

from PySide6.QtCore import QEvent, QObject, QRect, QSize, Qt, QTimer
from PySide6.QtWidgets import QFormLayout, QGridLayout, QLayout, QWidget, QWidgetItem


class FormLayoutWidgetItem(QWidgetItem):
    def __init__(self, widget: QWidget, formLayout: QFormLayout, itemRole: QFormLayout.ItemRole) -> None:
        super().__init__(widget)
        self._m_width = -1
        self._m_formLayout = formLayout
        self._m_itemRole = itemRole

    def sizeHint(self) -> QSize:
        size = super().sizeHint()
        if (self._m_width != -1):
            size.setWidth(self._m_width)
        return size

    def minimumSize(self):
        size = super().minimumSize()
        if (self._m_width != -1):
            size.setWidth(self._m_width)
        return size

    def maximumSize(self):
        size = super().maximumSize()
        if (self._m_width != -1):
            size.setWidth(self._m_width)
        return size

    def setWidth(self, width: int):
        if (width != self._m_width):
            self._m_width = width
            self.invalidate()

    def setGeometry(self, _rect: QRect):
        rect = _rect
        width = self.widget().sizeHint().width()
        if (self._m_itemRole == QFormLayout.ItemRole.LabelRole and self._m_formLayout.labelAlignment() & Qt.AlignmentFlag.AlignRight):
            rect.setLeft(rect.right() - width)
        super().setGeometry(rect)

    def formLayout(self):
        return self._m_formLayout
    
class ColumnResizer(QObject):
    def __init__(self, parent: QObject) -> None:
        super().__init__(parent)
        self._m_updateTimer = QTimer(self)
        self._m_widgets = []
        self._m_wrWidgetItemList = []
        self._m_gridColumnInfoList = []

        self._m_updateTimer.setSingleShot(True)
        self._m_updateTimer.setInterval(0)
        self._m_updateTimer.timeout.connect(self.updateWidth)

    def scheduleWidthUpdate(self):
        self._m_updateTimer.start()

    def addWidget(self, widget: QWidget):
        self._m_widgets.append(widget)
        widget.installEventFilter(self)
        self.scheduleWidthUpdate()

    def updateWidth(self):
        width = 0
        for widget in self._m_widgets:
            width = max(widget.sizeHint().width(), width)
        for item in self._m_wrWidgetItemList:
            item.setWidth(width)
            item.formLayout().update()
        for layout, column in self._m_gridColumnInfoList:
            layout.setColumnMinimumWidth(column, width)

    def eventFilter(self, _, event: QEvent):
        if (event.type() == QEvent.Type.Resize):
            self.scheduleWidthUpdate()
        return False

    def addWidgetsFromLayout(self, layout: QLayout, column: int):
        assert(column >= 0)
        if (isinstance(layout, QGridLayout)):
            self.addWidgetsFromGridLayout(layout, column)
        elif (isinstance(layout, QFormLayout)):
            if (column > QFormLayout.ItemRole.SpanningRole.value):
                print(f"ColumnResizer >> column should not be more than {QFormLayout.ItemRole.SpanningRole.value} for QFormLayout")
                return
            role = QFormLayout.ItemRole(column)
            self.addWidgetsFromFormLayout(layout, role)
        else:
            print(f"ColumnResizer >> Don't know how to handle layout {layout}")
        
    def addWidgetsFromGridLayout(self, layout: QGridLayout, column: int):
        for row in range(layout.rowCount()):
            item = layout.itemAtPosition(row, column)
            if (not item):
                continue
            widget = item.widget()
            if (not widget):
                continue
            self.addWidget(widget)
        self._m_gridColumnInfoList.append((layout, column))

    def addWidgetsFromFormLayout(self, layout: QFormLayout, role: QFormLayout.ItemRole):
        for row in range(layout.rowCount()):
            item = layout.itemAt(row, role)
            if (not item):
                continue
            widget = item.widget()
            if (not widget):
                continue
            layout.removeItem(item)
            del item
            newItem = FormLayoutWidgetItem(widget, layout, role)
            layout.setItem(row, role, newItem)
            self.addWidget(widget)
            self._m_wrWidgetItemList.append(newItem)
