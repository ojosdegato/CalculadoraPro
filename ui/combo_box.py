"""Common selection control for calculator settings, dates and converters."""

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QComboBox, QListView, QSizePolicy


class SelectionBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(10)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMaxVisibleItems(8)
        view = QListView()
        view.setObjectName("selectionList")
        view.setUniformItemSizes(True)
        view.setMouseTracking(True)
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        view.setVerticalScrollMode(QListView.ScrollMode.ScrollPerItem)
        view.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.setView(view)
        self.currentTextChanged.connect(self.setToolTip)

    def showPopup(self):
        view = self.view()
        view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        available = self.screen().availableGeometry()
        # Leave room for the scrollbar and frame without widening the form.
        extra = view.verticalScrollBar().sizeHint().width() + 6
        width = max(self.width(), view.sizeHintForColumn(0) + extra)
        view.setMinimumWidth(min(width, available.width() - 8))
        super().showPopup()
        view.setCurrentIndex(self.model().index(self.currentIndex(), self.modelColumn()))
        view.scrollTo(view.currentIndex(), QListView.ScrollHint.PositionAtCenter)

    def wheelEvent(self, event):
        # Scrolling a form should never change its units or language.
        if self.view().isVisible():
            super().wheelEvent(event)
        else:
            event.ignore()

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(self.palette().buttonText().color(), 2,
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        x = self.width() - 20
        y = self.height() / 2
        direction = -1 if self.view().isVisible() else 1
        painter.drawPolyline(QPolygonF([QPointF(x - 5, y - 2 * direction),
                                       QPointF(x, y + 3 * direction),
                                       QPointF(x + 5, y - 2 * direction)]))
