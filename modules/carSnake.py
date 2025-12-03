import turtle
import random
import math
import time

# These constants control the car's behavior
CAR_MAX_SPEED = 5.0        # Maximum speed (pixels per frame)
CAR_MIN_SPEED = 1.5        # Minimum speed when avoiding obstacles
CAR_TURN_RATE = 5.0        # How quickly the car can turn (degrees per frame)
SENSOR_RANGE = 120         # How far sensors can "see" (pixels)
SAFETY_DISTANCE = 50       # Minimum safe distance from obstacles (pixels)
WAYPOINT_REACH_DIST = 25   # How close to get to waypoint before moving to next

#Window setup
wn = turtle.Screen()
wn.title("Educational Autonomous Car Demo: Obstacle Avoidance!")
wn.bgcolor("dimgray")
wn.setup(width=1200, height=800)
wn.tracer(0)

# Sensor visualization turtle
sensor_turtle = turtle.Turtle()
sensor_turtle.hideturtle()
sensor_turtle.color("cyan")
sensor_turtle.pensize(1)
sensor_turtle.penup()

# Info display turtle (top-left corner)
info_display = turtle.Turtle()
info_display.hideturtle()
info_display.color("white")
info_display.penup()
info_display.goto(-580, 360)

# Target waypoint indicator
waypoint_marker = turtle.Turtle()
waypoint_marker.shape("circle")
waypoint_marker.color("lime")
waypoint_marker.shapesize(0.8)
waypoint_marker.penup()
waypoint_marker.hideturtle()

# Mode indicator
mode_display = turtle.Turtle()
mode_display.hideturtle()
mode_display.color("yellow")
mode_display.penup()
mode_display.goto(0, 360)

# track boundary
boundary = turtle.Turtle()
boundary.hideturtle()
boundary.pensize(3)
boundary.color("yellow")
boundary.penup()
boundary.goto(-350, -250)
boundary.pendown()
for _ in range(2):
    boundary.forward(700)
    boundary.left(90)
    boundary.forward(500)
    boundary.left(90)

# Boundary limits
BOUNDARY_X_MIN, BOUNDARY_X_MAX = -350, 350
BOUNDARY_Y_MIN, BOUNDARY_Y_MAX = -250, 250
BOUNDARY_MARGIN = 15

#obstacle setup
wall_thickness = 10
boundary_obstacles = [
    (-350 + wall_thickness, 0, 10),
    (350 - wall_thickness, 0, 10),
    (0, 250 - wall_thickness, 10),
    (0, -250 + wall_thickness, 10)
]

dynamic_obstacles = []
obstacle_shapes = []

def is_position_valid(x, y, r, car_pos=None):
    # Check if position is valid (not overlapping car or other obstacles)
    # Check boundary
    if not (BOUNDARY_X_MIN + r + 20 < x < BOUNDARY_X_MAX - r - 20 and
            BOUNDARY_Y_MIN + r + 20 < y < BOUNDARY_Y_MAX - r - 20):
        return False
    
    # Check car position
    if car_pos:
        car_x, car_y = car_pos
        if math.hypot(x - car_x, y - car_y) < r + 50:
            return False
    
    # Check other obstacles
    for obs_x, obs_y, obs_r in dynamic_obstacles:
        if math.hypot(x - obs_x, y - obs_y) < r + obs_r + 20:
            return False
    
    return True

def spawn_obstacle(car_pos=None):
    i = 0
    for i in range(50):  # Try 50 times to find valid position
        x = random.randint(-300, 300)
        y = random.randint(-200, 200)
        r = random.randint(10, 25)
        
        if is_position_valid(x, y, r, car_pos):
            t = turtle.Turtle()
            t.shape("circle")
            t.shapesize(r / 10)
            t.color("red")
            t.penup()
            t.goto(x, y)
            obstacle_shapes.append(t)
            dynamic_obstacles.append((x, y, r))
            return True
    return False

def remove_random_obstacle():
    if dynamic_obstacles:
        idx = random.randint(0, len(dynamic_obstacles) - 1)
        dynamic_obstacles.pop(idx)
        t = obstacle_shapes.pop(idx)
        t.clear()
        t.hideturtle()
        del t

def get_all_obstacles():
    return dynamic_obstacles + boundary_obstacles


track_waypoints = [
    (-300, 0),     
    (-180, -80),    
    (0, -120),      
    (180, -80),     
    (300, 0),       
    (240, 120),     
    (120, 200),     
    (0, 220),       
    (-120, 200),    
    (-240, 120),    
    (-300, 0)       
]

track_drawer = turtle.Turtle()
track_drawer.hideturtle()
track_drawer.pensize(2)
track_drawer.color("white")
track_drawer.penup()
track_drawer.goto(track_waypoints[0])
track_drawer.pendown()
# Draws track through waypoints
for wp in track_waypoints[1:] + [track_waypoints[0]]:
    track_drawer.goto(wp)


class TrackCar:
    def __init__(self, waypoints):
        self.car = turtle.Turtle()
        self.car.shape("triangle")
        self.car.color("blue")
        self.car.shapesize(1.5, 2)
        self.car.penup()
        self.car.goto(waypoints[0])

        # Calculate initial heading toward first waypoint
        # Turtle coordinates: 0° = East, 90° = North, 180° = West, 270° = South
        dx = waypoints[1][0] - waypoints[0][0]
        dy = waypoints[1][1] - waypoints[0][1]
        initial_heading = math.degrees(math.atan2(dy, dx))

        # Motion parameters
        self.speed = CAR_MAX_SPEED / 2
        self.current_heading = initial_heading
        self.target_heading = initial_heading
        
        # Set car's visual heading
        self.car.setheading(self.current_heading)

        # Sensor configuration
        self.sensor_range = SENSOR_RANGE
        self.sensor_angles = [-60, -45, -30, -15, 0, 15, 30, 45, 60]

        # Track-following
        self.waypoints = waypoints
        self.current_wp_index = 1
        self.stuck_counter = 0
        
        # tracking
        self.mode = "FOLLOWING TRACK"
        self.nearest_obstacle_dist = SENSOR_RANGE
        self.laps_completed = 0

    def scan_environment(self, obstacles):
        
        #this function simulates a LIDAR or ultrasonic sensor array.
        # It casts rays at different angles to detect obstacles.
        
        # 1. For each sensor angle, cast a ray from the car
        # 2. Check points along the ray for obstacle intersections
        # 3. Return the distance to the nearest obstacle in each direction
       
        readings = []
        car_x, car_y = self.car.xcor(), self.car.ycor()
        
        for angle in self.sensor_angles:
            sensor_heading = (self.current_heading + angle) % 360
            rad = math.radians(sensor_heading)
            min_dist = self.sensor_range
            
            # Cast ray and check intersections
            # This simulates a real sensor scanning the environment
            for dist in range(1, int(self.sensor_range), 2):
                # Calculate point along the sensor ray
                check_x = car_x + dist * math.cos(rad)
                check_y = car_y + dist * math.sin(rad)
                
                # Check obstacles
                for obs_x, obs_y, r in obstacles:
                    if math.hypot(check_x - obs_x, check_y - obs_y) < r:
                        min_dist = min(min_dist, dist)
                        break
                
                if min_dist < self.sensor_range:
                    break
            
            readings.append(min_dist)
        return readings

    def set_target_heading(self, angle):
        self.target_heading = angle % 360

    def update_heading(self):
        # attempt at smooth steering
        # Calculate shortest angular distance
        diff = (self.target_heading - self.current_heading + 180) % 360 - 180
        
        if abs(diff) < CAR_TURN_RATE:
            self.current_heading = self.target_heading
        elif diff > 0:
            self.current_heading = (self.current_heading + CAR_TURN_RATE) % 360
        else:
            self.current_heading = (self.current_heading - CAR_TURN_RATE) % 360
        
        self.car.setheading(self.current_heading)

    def move_forward(self):
        # moves forward including diagonally
        rad = math.radians(self.current_heading)
        new_x = self.car.xcor() + self.speed * math.cos(rad)
        new_y = self.car.ycor() + self.speed * math.sin(rad)
        
        # Keep within boundaries
        new_x = max(BOUNDARY_X_MIN + BOUNDARY_MARGIN, min(BOUNDARY_X_MAX - BOUNDARY_MARGIN, new_x))
        new_y = max(BOUNDARY_Y_MIN + BOUNDARY_MARGIN, min(BOUNDARY_Y_MAX - BOUNDARY_MARGIN, new_y))
        
        self.car.goto(new_x, new_y)

    def follow_track(self):
        # The car navigates through a series of waypoints in sequence.
        # when it gets close to a waypoint, it moves to the next one.
        target_x, target_y = self.waypoints[self.current_wp_index]
        dx = target_x - self.car.xcor()
        dy = target_y - self.car.ycor()
        
        # Calculate angle to next waypoint using atan2
        angle_to_wp = math.degrees(math.atan2(dy, dx))
        self.set_target_heading(angle_to_wp)
        
        # Advance to next waypoint if close enough
        if math.hypot(dx, dy) < WAYPOINT_REACH_DIST:
            self.current_wp_index = (self.current_wp_index + 1) % len(self.waypoints)
            self.stuck_counter = 0
            
            # Count laps
            if self.current_wp_index == 0:
                self.laps_completed += 1

    def update(self):
        # works in two modes:
        # 1. TRACK FOLLOWING: Navigate waypoints when path is clear
        # 2. OBSTACLE AVOIDANCE: Steer away from obstacles when detected
        # 
        # The car uses a weighted sensor fusion approach:
        # - Sensors closer to the front have more influence
        # - Closer obstacles create stronger avoidance responses
        
        all_obstacles = get_all_obstacles()
        sensor_readings = self.scan_environment(all_obstacles)
    
        # Calculate nearest obstacle distance (for display)
        self.nearest_obstacle_dist = min(sensor_readings)
        
        # Calculate distance to current waypoint
        target_x, target_y = self.waypoints[self.current_wp_index]
        dx = target_x - self.car.xcor()
        dy = target_y - self.car.ycor()
        distance_to_waypoint = math.hypot(dx, dy)
        
        # Show target waypoint
        waypoint_marker.goto(target_x, target_y)
        waypoint_marker.showturtle()
        
        # Update info display
        info_display.clear()
        info_display.write(
            f"Speed: {self.speed:.1f} / {CAR_MAX_SPEED:.1f}\n"
            f"Heading: {self.current_heading:.0f}°\n"
            f"Nearest Obstacle: {self.nearest_obstacle_dist:.0f} px\n"
            f"Waypoint Distance: {distance_to_waypoint:.0f} px\n"
            f"Waypoint: {self.current_wp_index}/{len(self.waypoints)}\n"
            f"Laps: {self.laps_completed}\n"
            f"\nPress ESC to quit",
            font=("Courier", 11, "normal"),
            align="left"
        )
        
        # Draw mode indicator
        mode_color = "red" if self.mode == "AVOIDING OBSTACLES" else "lime"
        mode_display.clear()
        mode_display.color(mode_color)
        mode_display.write(
            f"MODE: {self.mode}",
            font=("Arial", 16, "bold"),
            align="center"
        )
    
        # Draw sensors (cyan = clear, red = obstacle detected)
        sensor_turtle.clear()
        car_x, car_y = self.car.xcor(), self.car.ycor()
        for i, angle in enumerate(self.sensor_angles):
            # Color sensors based on obstacle proximity
            if sensor_readings[i] < SAFETY_DISTANCE:
                sensor_turtle.color("red")
                sensor_turtle.pensize(2)
            else:
                sensor_turtle.color("cyan")
                sensor_turtle.pensize(1)
                
            sensor_turtle.goto(car_x, car_y)
            sensor_turtle.setheading(self.current_heading + angle)
            sensor_turtle.pendown()
            sensor_turtle.forward(sensor_readings[i])
            sensor_turtle.penup()
    
        # --- OBSTACLE AVOIDANCE ALGORITHM ---
        
        center_index = len(self.sensor_angles) // 2
        
        # Calculate weighted steering force
        # This is key: we combine all sensor readings into a single steering decision
        steering_force = 0
        obstacle_detected = False
        
        for i, reading in enumerate(sensor_readings):
            if reading < SAFETY_DISTANCE:
                obstacle_detected = True
                # Weight by sensor angle: side sensors push harder
                angle_weight = self.sensor_angles[i] / 60.0
                # Weight by distance: closer obstacles push harder
                distance_weight = (SAFETY_DISTANCE - reading) / SAFETY_DISTANCE
                # Negative because we want to turn AWAY from obstacles
                steering_force -= angle_weight * distance_weight
        
        if obstacle_detected:
            # AVOIDANCE MODE: Steer away from obstacles
            self.mode = "AVOIDING OBSTACLES"
            avoidance_angle = steering_force * 45  # Scale to degrees
            self.set_target_heading((self.current_heading + avoidance_angle) % 360)
            
            # Slow down based on front sensor - more gradual reduction
            front_clearance = sensor_readings[center_index]
            if front_clearance < SAFETY_DISTANCE * 0.5:
                # Very close - slow down significantly
                self.speed = CAR_MIN_SPEED
            elif front_clearance < SAFETY_DISTANCE:
                # Moderately close - reduce speed proportionally
                speed_factor = front_clearance / SAFETY_DISTANCE
                self.speed = CAR_MIN_SPEED + (CAR_MAX_SPEED - CAR_MIN_SPEED) * speed_factor * 0.6
            else:
                # At safety distance - maintain moderate speed
                self.speed = CAR_MAX_SPEED * 0.7
        else:
            # TRACK FOLLOWING MODE: Navigate to waypoints
            self.mode = "FOLLOWING TRACK"
            self.speed = CAR_MAX_SPEED
            self.follow_track()
    
        # Apply motion
        self.update_heading()
        self.move_forward()
        
        # Stuck detection (if car doesn't reach waypoint for too long)
        self.stuck_counter += 1
        if self.stuck_counter > 300:
            # Skip to next waypoint if stuck
            self.current_wp_index = (self.current_wp_index + 1) % len(self.waypoints)
            self.stuck_counter = 0

# Main Driver
car = TrackCar(track_waypoints)

# Initial obstacle spawn
for _ in range(6):
    spawn_obstacle((car.car.xcor(), car.car.ycor()))

running = True
spawn_timer = 0
remove_timer = 0
frame_time = 1/30  # 30 FPS

def stop():
    global running
    running = False

# exit handle
wn.onkey(stop, "Escape")
wn.listen()

# Instructions
instructions = turtle.Turtle()
instructions.hideturtle()
instructions.color("white")
instructions.penup()
instructions.goto(0, -350)
instructions.write(
    "Watch how the car uses sensors (cyan/red lines) to detect and avoid obstacles!\n"
    "The car switches between TRACK FOLLOWING and OBSTACLE AVOIDANCE modes.",
    font=("Arial", 12, "normal"),
    align="center"
)

try:
    while running:
        start_time = time.time()
        
        car.update()
        wn.update()

        spawn_timer += 1
        remove_timer += 1
        
        # Dynamically add/remove obstacles
        if spawn_timer > 120 and len(dynamic_obstacles) < 10:
            spawn_obstacle((car.car.xcor(), car.car.ycor()))
            spawn_timer = 0
        
        if remove_timer > 180 and len(dynamic_obstacles) > 3:
            remove_random_obstacle()
            remove_timer = 0

        # Frame timing
        elapsed = time.time() - start_time
        if elapsed < frame_time:
            time.sleep(frame_time - elapsed)

except turtle.Terminator:
    pass
finally:
    try:
        wn.bye()
    except:
        pass