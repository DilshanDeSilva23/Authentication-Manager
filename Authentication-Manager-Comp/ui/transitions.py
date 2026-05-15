from PySide6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve, Property, QObject
from PySide6.QtWidgets import QStackedWidget, QWidget
from PySide6.QtGui import QPainter

class SlideAnimator(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0.0

    @Property(float)
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        self._value = value

class SlidingStackedWidget(QStackedWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self._animator = SlideAnimator(self)
        self._next_index = 0
        self._animation_in_progress = False
        self._vertical = False
        self._wrap = False
        self._speed = 500
        self._animation = None
        self._current_widget = None
        self._next_widget = None
        self._point_current = QPoint(0, 0)
        self._point_next = QPoint(0, 0)
        
    def setSpeed(self, speed):
        
        self._speed = speed

    def setVerticalMode(self, vertical):
        
        self._vertical = vertical

    def setWrap(self, wrap):
        
        self._wrap = wrap

    def slideInNext(self):
        
        now = self.currentIndex()
        if self._wrap or now < self.count() - 1:
            self.slideToIndex(now + 1)

    def slideInPrev(self):
        
        now = self.currentIndex()
        if self._wrap or now > 0:
            self.slideToIndex(now - 1)

    def slideToIndex(self, next, direction=None):
        
        if self._animation_in_progress:
            return
            
        if next > self.count() - 1:
            next = 0 if self._wrap else self.count() - 1
        elif next < 0:
            next = self.count() - 1 if self._wrap else 0
            
        if next == self.currentIndex():
            return

        self._next_index = next
        

        if direction is None:
            if next > self.currentIndex():
                direction = 1  
            else:
                direction = -1  
                

        self._current_widget = self.currentWidget()
        self._next_widget = self.widget(next)
        

        if self._vertical:
            offset = self.frameRect().height()
            self._point_current = QPoint(0, 0)
            self._point_next = QPoint(0, -offset if direction > 0 else offset)
        else:
            offset = self.frameRect().width()
            self._point_current = QPoint(0, 0)
            self._point_next = QPoint(-offset if direction > 0 else offset, 0)
            

        self._next_widget.setGeometry(self.frameRect())
        

        self._current_widget.move(self._point_current)
        self._next_widget.move(self._point_next)
        

        self._next_widget.show()
        self._next_widget.raise_()
        

        self._animation_in_progress = True
        
        self._animation = QPropertyAnimation(self._animator, b"value", self)
        self._animation.setStartValue(0.0)
        self._animation.setEndValue(1.0)
        self._animation.setDuration(self._speed)
        self._animation.setEasingCurve(QEasingCurve.InOutExpo)
        self._animation.valueChanged.connect(self._animate)
        self._animation.finished.connect(self._animation_finished)
        self._animation.start()

    def _animate(self, value):
        
        if self._vertical:
            rect = self.frameRect()
            height = rect.height()
            current_pos = self._point_current.y() + (height * value)
            next_pos = self._point_next.y() + (height * value)
            self._current_widget.move(self._point_current.x(), int(current_pos))
            self._next_widget.move(self._point_next.x(), int(next_pos))
        else:
            rect = self.frameRect()
            width = rect.width()
            current_pos = self._point_current.x() + (width * value)
            next_pos = self._point_next.x() + (width * value)
            self._current_widget.move(int(current_pos), self._point_current.y())
            self._next_widget.move(int(next_pos), self._point_next.y())

    def _animation_finished(self):
        
        self._animation_in_progress = False
        self._current_widget.hide()
        self._current_widget.move(self._point_current)
        self._next_widget.move(self._point_current)
        self.setCurrentIndex(self._next_index)
        

        self.currentChanged.emit(self._next_index) 