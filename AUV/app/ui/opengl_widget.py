import math
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import glutSolidSphere, glutInit
import ctypes


class OpenGLWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.last_time = 0
        self.angle = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(16)
        self.camera_distance = 50.0
        self.waves = []
        self._wave_color_success = (0.2, 0.7, 1.0, 0.4)
        self._wave_color_loss = (1.0, 0.2, 0.2, 0.5)
        self._list_ship = None
        self._list_seabed = None
        self._list_rocks = None
        self._list_auv = None
        self.auv_pos = (10.0, -5.0, 0.0)
        self.auv_heading = 0.0

    def initializeGL(self):
        # background / water color
        glClearColor(0.0, 0.08, 0.14, 1.0)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glShadeModel(GL_SMOOTH)
        # lighting
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)
        ambient = (ctypes.c_float * 4)(0.05, 0.07, 0.09, 1.0)
        diffuse = (ctypes.c_float * 4)(0.8, 0.85, 0.9, 1.0)
        specular = (ctypes.c_float * 4)(0.9, 0.9, 0.9, 1.0)
        glLightfv(GL_LIGHT0, GL_AMBIENT, ambient)
        glLightfv(GL_LIGHT0, GL_DIFFUSE, diffuse)
        glLightfv(GL_LIGHT0, GL_SPECULAR, specular)
        glLightfv(GL_LIGHT0, GL_POSITION, (0.0, 80.0, 60.0, 1.0))
        # subtle fill light
        glLightfv(GL_LIGHT1, GL_AMBIENT, (ctypes.c_float * 4)(0.02, 0.02, 0.03, 1.0))
        glLightfv(GL_LIGHT1, GL_DIFFUSE, (ctypes.c_float * 4)(0.4, 0.45, 0.5, 1.0))
        glLightfv(GL_LIGHT1, GL_POSITION, (50.0, 40.0, -30.0, 1.0))

        # fog (underwater feel)
        glEnable(GL_FOG)
        glFogfv(GL_FOG_COLOR, (ctypes.c_float * 4)(0.0, 0.07, 0.12, 1.0))
        glFogf(GL_FOG_DENSITY, 0.012)
        glFogf(GL_FOG_START, 40.0)
        glFogf(GL_FOG_END, 300.0)
        glFogi(GL_FOG_MODE, GL_EXP2)

        # prepare display lists for static geometry
        # Initialize GLUT (needed for some primitives)
        try:
            glutInit()
        except Exception:
            pass
        self._create_display_lists()

    def resizeGL(self, w: int, h: int):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(60.0, w / max(h, 1), 0.1, 500.0)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        # place camera a bit above and behind for better ship/AUV view
        eye_x = self.camera_distance
        eye_y = max(15.0, self.camera_distance * 0.35)
        eye_z = self.camera_distance
        gluLookAt(eye_x, eye_y, eye_z, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
        # animation/frame update
        self.angle += 0.6
        # slight pitch for better perspective
        glRotatef(-18.0, 1.0, 0.0, 0.0)
        self._draw_scene()
        self._draw_waves()

    def add_wave(self, event: dict):
        # event: {from, to, origin, time, loss}
        w = {
            "origin": tuple(event.get("origin", (0.0, 0.0, 0.0))),
            "radius": 0.0,
            "start": event.get("time", 0.0),
            "loss": bool(event.get("loss", False)),
            "echo": bool(event.get("echo", False)),
        }
        self.waves.append(w)

    def _draw_waves(self):
        # Simple expanding rings centered at origin X,Z with Y at water depth
        if not self.waves:
            return
        current = QTimer().remainingTime()  # dummy to avoid import time
        # we'll use frame time via angle increment as simple driver
        glPushAttrib(GL_ENABLE_BIT | GL_COLOR_BUFFER_BIT)
        glDisable(GL_LIGHTING)
        to_remove = []
        for i, w in enumerate(self.waves):
            # increase radius per frame (frame driven)
            w["radius"] += 4.0
            ox, oy, oz = w["origin"]
            r = w["radius"]
            # strength can be provided by event; default 1.0
            strength = float(w.get("strength", 1.0))
            # alpha decays with radius and strength
            alpha = max(0.0, strength * (1.0 - r / 400.0))
            color = self._wave_color_loss if w["loss"] else self._wave_color_success
            # draw semi-transparent filled ring (approximated by triangle strip)
            segments = 64
            glBegin(GL_TRIANGLE_STRIP)
            inner = max(0.0, r - 2.0)
            for s in range(segments + 1):
                theta = 2.0 * math.pi * s / segments
                cos_t = math.cos(theta)
                sin_t = math.sin(theta)
                x_in = ox + inner * cos_t
                z_in = oz + inner * sin_t
                x_out = ox + r * cos_t
                z_out = oz + r * sin_t
                y = oy - 1.0
                glColor4f(color[0], color[1], color[2], alpha * color[3])
                glVertex3f(x_in, y, z_in)
                glVertex3f(x_out, y, z_out)
            glEnd()
            if r > 800.0 or alpha <= 0.005:
                to_remove.append(i)
        # remove old waves
        for idx in reversed(to_remove):
            self.waves.pop(idx)
        glPopAttrib()

    def _draw_scene(self):
        # use display lists where possible
        if self._list_seabed:
            glCallList(self._list_seabed)
        if self._list_rocks:
            glCallList(self._list_rocks)
        if self._list_ship:
            # apply bobbing animation when drawing the ship
            ship_y = 20.0 + math.sin(self.angle * 0.03) * 0.8
            glPushMatrix()
            glTranslatef(-20.0, ship_y, 0.0)
            glCallList(self._list_ship)
            glPopMatrix()
        # draw AUV dynamic
        self._draw_auv()

    def _draw_ocean_surface(self):
        # animated ocean surface with subtle waves and color gradient
        glDisable(GL_LIGHTING)
        glBegin(GL_QUADS)
        step = 20.0
        cols = int(400 / step)
        rows = int(400 / step)
        for i in range(cols):
            for j in range(rows):
                x0 = -200.0 + i * step
                z0 = -200.0 + j * step
                x1 = x0 + step
                z1 = z0 + step
                # wave height variation
                h0 = 20.0 + math.sin((x0 + self.angle) * 0.02) * 0.8 + math.cos((z0 + self.angle) * 0.02) * 0.6
                h1 = 20.0 + math.sin((x1 + self.angle) * 0.02) * 0.8 + math.cos((z1 + self.angle) * 0.02) * 0.6
                # color variation
                c = 0.12 + 0.28 * math.sin((x0 + z0 + self.angle) * 0.01)
                glColor4f(0.0 + c, 0.18 + c * 0.5, 0.28 + c * 0.7, 0.9)
                glVertex3f(x0, h0, z0)
                glVertex3f(x1, h1, z0)
                glVertex3f(x1, h1, z1)
                glVertex3f(x0, h0, z1)
        glEnd()
        glEnable(GL_LIGHTING)

    def _draw_seabed(self):
        glColor4f(0.0, 0.1, 0.05, 1.0)
        glBegin(GL_QUADS)
        glVertex3f(-200.0, -20.0, -200.0)
        glVertex3f(200.0, -20.0, -200.0)
        glVertex3f(200.0, -20.0, 200.0)
        glVertex3f(-200.0, -20.0, 200.0)
        glEnd()

    def _draw_ship(self):
        # kept for fallback if needed
        glPushMatrix()
        glTranslatef(-20.0, 20.0, 0.0)
        glColor3f(0.8, 0.8, 0.9)
        glBegin(GL_QUADS)
        glVertex3f(-6.0, 0.0, -3.0)
        glVertex3f(6.0, 0.0, -3.0)
        glVertex3f(6.0, 0.0, 3.0)
        glVertex3f(-6.0, 0.0, 3.0)
        glEnd()
        glPopMatrix()

    def _draw_auv(self):
        # AUV uses dynamic pose
        glPushMatrix()
        x, y, z = self.auv_pos
        glTranslatef(float(x), float(y), float(z))
        # heading: rotate around Y
        glRotatef(self.auv_heading, 0.0, 1.0, 0.0)
        # body material (bright yellow for visibility)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (ctypes.c_float * 4)(0.95, 0.78, 0.12, 1.0))
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (ctypes.c_float * 4)(0.8, 0.8, 0.8, 1.0))
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 32.0)
        # body
        if self._list_auv:
            glCallList(self._list_auv)
        else:
            self._draw_cylinder(0.5, 4.0)
        # navigation light
        glPushMatrix()
        glTranslatef(0.0, 0.5, 1.8)
        glColor3f(1.0, 0.0, 0.2)
        glutSolidSphere(0.08, 8, 8)
        glPopMatrix()
        # draw vertical depth line to surface (y=20.0)
        try:
            surf_y = 20.0
            glDisable(GL_LIGHTING)
            glLineWidth(2.0)
            glColor4f(0.2, 0.6, 1.0, 0.8)
            glBegin(GL_LINES)
            glVertex3f(0.0, 0.0, 0.0)
            glVertex3f(0.0, surf_y - float(y), 0.0)
            glEnd()
            glEnable(GL_LIGHTING)
        except Exception:
            pass
        glPopMatrix()

    def _draw_cylinder(self, radius: float, length: float):
        sides = 16
        glBegin(GL_QUAD_STRIP)
        for i in range(sides + 1):
            theta = 2.0 * math.pi * i / sides
            x = radius * math.cos(theta)
            z = radius * math.sin(theta)
            glNormal3f(math.cos(theta), 0.0, math.sin(theta))
            glVertex3f(x, 0.0, z)
            glVertex3f(x, length, z)
        glEnd()
        glBegin(GL_POLYGON)
        for i in range(sides):
            theta = 2.0 * math.pi * i / sides
            glVertex3f(radius * math.cos(theta), 0.0, radius * math.sin(theta))
        glEnd()
        glBegin(GL_POLYGON)
        for i in range(sides):
            theta = 2.0 * math.pi * i / sides
            glVertex3f(radius * math.cos(theta), length, radius * math.sin(theta))
        glEnd()

    def _create_display_lists(self):
        # seabed
        self._list_seabed = glGenLists(1)
        glNewList(self._list_seabed, GL_COMPILE)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (ctypes.c_float * 4)(0.02, 0.06, 0.03, 1.0))
        glBegin(GL_QUADS)
        glVertex3f(-200.0, -20.0, -200.0)
        glVertex3f(200.0, -20.0, -200.0)
        glVertex3f(200.0, -20.0, 200.0)
        glVertex3f(-200.0, -20.0, 200.0)
        glEnd()
        glEndList()

        # rocks
        self._list_rocks = glGenLists(1)
        glNewList(self._list_rocks, GL_COMPILE)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (ctypes.c_float * 4)(0.08, 0.05, 0.03, 1.0))
        for rx, ry, rz in [(-30, -18, -20), (20, -16, 30), (5, -15, -5)]:
            glPushMatrix()
            glTranslatef(rx, ry, rz)
            glutSolidSphere(3.0, 12, 8)
            glPopMatrix()
        glEndList()

        # ship (simple hull)
        self._list_ship = glGenLists(1)
        glNewList(self._list_ship, GL_COMPILE)
        # hull (scaled sphere) - centered at origin; caller will position
        glPushMatrix()
        glScalef(6.0, 1.2, 3.0)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (ctypes.c_float * 4)(0.2, 0.2, 0.25, 1.0))
        glutSolidSphere(1.0, 24, 12)
        glPopMatrix()
        # superstructure
        glPushMatrix()
        glTranslatef(0.0, 1.2, 0.0)
        glScalef(2.0, 1.0, 1.2)
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE, (ctypes.c_float * 4)(0.92, 0.92, 0.95, 1.0))
        glutSolidSphere(0.5, 16, 12)
        glPopMatrix()
        glEndList()

        # AUV static body
        self._list_auv = glGenLists(1)
        glNewList(self._list_auv, GL_COMPILE)
        q = gluNewQuadric()
        glPushMatrix()
        glRotatef(-90, 0, 1, 0)
        gluCylinder(q, 0.5, 0.5, 4.0, 16, 4)
        glPopMatrix()
        gluDeleteQuadric(q)
        glEndList()

    def set_auv_pose(self, telemetry: dict):
        try:
            x = float(telemetry.get('x', self.auv_pos[0]))
            y = float(telemetry.get('y', self.auv_pos[1]))
            z = float(telemetry.get('z', self.auv_pos[2]))
            heading = float(telemetry.get('heading', self.auv_heading))
            self.auv_pos = (x, y, z)
            self.auv_heading = heading
        except Exception:
            pass
