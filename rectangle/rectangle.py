class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        # A generator: every iteration starts fresh, length first, then width.
        yield {"length": self.length}
        yield {"width": self.width}
