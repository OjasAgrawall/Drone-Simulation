import threading, serial, time, pygame, math, random

pygame.init()

PORT, BAUD = "COM4", 115200

WINDOW_X = 1280
WINDOW_Y = 720

data = {"Pitch": 0.00, "Roll": 0.00, "Yaw": 0.00, "Altitude(m)": 0.00, "Joystick Data": 0, "Temp": 0.00}

def reader():
    global data
    try:
        with serial.Serial(PORT, BAUD, timeout=1) as ser:
            while True:
                line = ser.readline().decode(errors="ignore").strip()
                key, sep, value = line.partition(":")
                if key == ("Temp(C)"):
                    key, sep, value = value.strip().partition("=")

                if key == "Joystick Data":
                    data[key] = value

                elif key in data:
                    try:
                        data[key] = float(value)
                    except ValueError:
                        pass
    except Exception as e:
        print("Reader thread died:", repr(e))

threading.Thread(target=reader, daemon=True).start()

class Point2D:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Point3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

class Vertex:
    def __init__(self, start, end):
        self.start = start
        self.end = end

class Render3D:
    def __init__(self, points, vertexes, rotationX, rotationY, size=100, fov=10, color=(0, 255, 0)):
        self.points = points
        self.vertexes = vertexes
        self.rotationX = rotationX
        self.rotationY = rotationY
        self.size = size
        self.fov = fov
        self.color = color

    def projection(self, point):
        return Point2D(WINDOW_X / 2 + (self.fov * point.x) / (self.fov + point.z) * self.size, WINDOW_Y / 2 + (self.fov * point.y) / (self.fov + point.z) * self.size)

    def rotateX(self, point, rotation):
        returnPoint = Point3D(0, 0, 0)
        returnPoint.x = point.x
        returnPoint.y = math.cos(rotation) * point.y - math.sin(rotation) * point.z
        returnPoint.z = math.sin(rotation) * point.y + math.cos(rotation) * point.z
        return returnPoint
        

    def rotateY(self, point, rotation):
        returnPoint = Point3D(0, 0, 0)
        returnPoint.x = math.cos(rotation) * point.x - math.sin(rotation) * point.z
        returnPoint.y = point.y
        returnPoint.z = math.sin(rotation) * point.x + math.cos(rotation) * point.z
        return returnPoint

    def render(self):
        for vertex in self.vertexes:
            rotatedStartPoint = self.rotateX(self.rotateY(self.points[vertex.start], self.rotationX), self.rotationY)
            rotatedEndPoint = self.rotateX(self.rotateY(self.points[vertex.end], self.rotationX), self.rotationY)

            start = self.projection(rotatedStartPoint)
            end = self.projection(rotatedEndPoint)

            pygame.draw.line(screen, self.color, (start.x, start.y), (end.x, end.y))

cube_points = [Point3D(-1, -1, -0.2), Point3D(-1, -1, 0.2), 
                Point3D(1, -1, -0.2), Point3D(-1, 1, -0.2),
                Point3D(-1, 1, 0.2), Point3D(1, -1, 0.2),
                Point3D(1, 1, -0.2), Point3D(1, 1, 0.2)]

cube_vertexes = [Vertex(0, 1), Vertex(0, 2), Vertex(0, 3),
                 Vertex(2, 5), Vertex(3, 6), Vertex(3, 4),
                 Vertex(4, 7), Vertex(6, 7), Vertex(7, 5),
                 Vertex(5, 1), Vertex(4, 1), Vertex(2, 6),]

cube = Render3D(cube_points, cube_vertexes, 0, 0)

fonts = pygame.font.get_fonts()

fonts.remove("mongolianbaiti")

text_font = pygame.font.SysFont("helvetica", 30)


def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


screen = pygame.display.set_mode((WINDOW_X, WINDOW_Y))
clock = pygame.time.Clock()

font_num = 0
running = True
while running:

    # print(data)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))

    cube.render()

    # draw_text(f"Pitch: {data['Pitch']} at {fonts[font_num]}", pygame.font.SysFont(fonts[font_num], 30), (255, 255, 255), 100, 100)
    draw_text(f"Pitch: {data['Pitch']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 50, WINDOW_Y - 200)
    draw_text(f"Roll: {data['Roll']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 350, WINDOW_Y - 200)
    draw_text(f"Yaw: {data['Yaw']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 650, WINDOW_Y - 200)
    draw_text(f"Altitude(m): {data['Altitude(m)']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 950, WINDOW_Y - 200)
    draw_text(f"Joystick Data: {data['Joystick Data']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 50, WINDOW_Y - 100)
    draw_text(f"Temp: {data['Temp']}", pygame.font.SysFont("consolas", 30, bold=True), (0, 255, 0), 950, WINDOW_Y - 100)

    cube.rotationX = -math.radians(data["Pitch"])
    cube.rotationY = -math.radians(data["Roll"] + 90)

    pygame.display.flip()
    clock.tick(60)
    
pygame.quit()