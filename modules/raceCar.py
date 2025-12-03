import turtle
import random
import math
import time

RACE_DISTANCE = 400  
CAR_MAX_SPEED = 8.0  
CAR_MIN_SPEED = 1.0  
CAR_TURN_RATE = 6.0  
SENSOR_RANGE = 100   
SAFETY_DISTANCE = 45 
WAYPOINT_REACH_DIST = 20  

STRATEGY_CONSERVATIVE = "Conservative Safety-First"
STRATEGY_BALANCED = "Balanced Performance"
STRATEGY_AGGRESSIVE = "Aggressive Risk-Taking"

# all screen setup and drawing stuff
wn = turtle.Screen()
wn.title("Autonomous Vehicle AI Strategies - 400m Race Competition")
wn.bgcolor("lightgray")
wn.setup(width=1200, height=700)
wn.tracer(0)  

road_surface = turtle.Turtle()
road_surface.hideturtle()
road_surface.penup()
road_surface.goto(-480, -180)
road_surface.color("darkgray")
road_surface.begin_fill()
for _ in range(2):
    road_surface.forward(960)
    road_surface.left(90)
    road_surface.forward(360)
    road_surface.left(90)
road_surface.end_fill()

lane_marker = turtle.Turtle()
lane_marker.hideturtle()
lane_marker.color("white")
lane_marker.pensize(2)
lane_marker.penup()

for x in range(-480, 480, 30):
    lane_marker.goto(x, 0)
    lane_marker.pendown()
    lane_marker.goto(x + 15, 0)
    lane_marker.penup()

for lane_y in [-60, 60]:
    for x in range(-480, 480, 40):
        lane_marker.goto(x, lane_y)
        lane_marker.pendown()
        lane_marker.goto(x + 20, lane_y)
        lane_marker.penup()

track_boundary = turtle.Turtle()
track_boundary.hideturtle()
track_boundary.pensize(6)
track_boundary.color("yellow")
track_boundary.penup()
track_boundary.goto(-480, -180)
track_boundary.pendown()
for _ in range(2):
    track_boundary.forward(960)
    track_boundary.left(90)
    track_boundary.forward(360)
    track_boundary.left(90)

start_line = turtle.Turtle()
start_line.hideturtle()
start_line.pensize(5)
start_line.color("green")
start_line.penup()
start_line.goto(-450, -180)
start_line.pendown()
start_line.left(90)
start_line.forward(360)

finish_line = turtle.Turtle()
finish_line.hideturtle()
finish_line.pensize(5)
finish_line.color("red")
finish_line.penup()
finish_line.goto(440, -180)
finish_line.pendown()
finish_line.left(90)
finish_line.forward(360)

info_display = turtle.Turtle()
info_display.hideturtle()
info_display.color("black")
info_display.penup()
info_display.goto(-380, 290)

status_display = turtle.Turtle()
status_display.hideturtle()
status_display.color("darkblue")
status_display.penup()
status_display.goto(0, 300)

stats_display = turtle.Turtle()
stats_display.hideturtle()
stats_display.color("darkgreen")
stats_display.penup()
stats_display.goto(350, 290)

obstacles = []
obstacle_shapes = []
obstacle_types = []

def create_obstacle(x, y, size, obs_type="traffic"):
    
    #Create various 'types' of obstacles
    #    x, y: Position
    #    size: radius in pixels
    #    obs_type: type
    
    t = turtle.Turtle()
    if obs_type == "traffic":
        t.shape("square")
        t.color("orange")
    elif obs_type == "construction":
        t.shape("circle")
        t.color("red")
    else:  
        t.shape("triangle")
        t.color("purple")
    
    t.shapesize(size/10, size/10)
    t.penup()
    t.goto(x, y)
    obstacle_shapes.append(t)
    obstacles.append((x, y, size))
    obstacle_types.append(obs_type)
    
    
    label = turtle.Turtle()
    label.hideturtle()
    label.color("white")
    label.penup()
    label.goto(x, y - size - 8)

# obstacle pattern
create_obstacle(-300, -90, 18, "traffic")
create_obstacle(-200, 70, 20, "construction")
create_obstacle(-100, -50, 15, "pedestrian")
create_obstacle(0, 80, 22, "traffic")
create_obstacle(100, -80, 19, "construction")
create_obstacle(200, 50, 16, "traffic")
create_obstacle(300, -60, 21, "pedestrian")
create_obstacle(350, 90, 17, "construction")


class AutonomousVehicle:
    
    #Represents an autonomous vehicle with specific AI decision-making strategy.
    #
    #This class models real-world autonomous vehicle systems with different
    #approaches to the speed vs. safety trade-off in self-driving vehicles.
    #
    #- CONSERVATIVE: prioritizes safety
    #- BALANCED: balances speed and safety
    #- AGGRESSIVE: optimizes for efficiency    
    
    def __init__(self, color, strategy, start_y, car_name):
       
        self.vehicle = turtle.Turtle()
        self.vehicle.shape("square")
        self.vehicle.color(color)
        self.vehicle.shapesize(1.5, 2.2)
        self.vehicle.penup()
        self.vehicle.goto(-450, start_y)
        self.car_name = car_name
        
        # AI parameters
        self.strategy = strategy
        if strategy == STRATEGY_CONSERVATIVE:
            # Conservative
            #Lower base speed for more reaction time
            #Very low risk tolerance
            #Extended sensor range to detect hazards early
            #Larger safety buffer around obstacles
            self.base_speed = CAR_MAX_SPEED * 0.65
            self.risk_tolerance = 0.15
            self.sensor_range = SENSOR_RANGE * 1.3
            self.reaction_distance = SAFETY_DISTANCE * 1.5
            self.description = "Maximizes safety, slower progress"
        elif strategy == STRATEGY_BALANCED:
            # Balanced:
            # Moderate speed and safety parameters
            # Standard sensor configuration
            # Reasonable risk acceptance for real-world deployment
            self.base_speed = CAR_MAX_SPEED * 0.80
            self.risk_tolerance = 0.45
            self.sensor_range = SENSOR_RANGE
            self.reaction_distance = SAFETY_DISTANCE
            self.description = "Balanced speed and safety"
        else: 
            # Aggressive:
            #Higher speed to minimize travel time
            #Higher risk tolerance
            #Shorter sensor range (relies on quick reactions)
            #Smaller safety margins
            self.base_speed = CAR_MAX_SPEED * 0.95
            self.risk_tolerance = 0.75
            self.sensor_range = SENSOR_RANGE * 0.75
            self.reaction_distance = SAFETY_DISTANCE * 0.7
            self.description = "Speed-focused, higher risk"
            
        self.speed = self.base_speed
        self.current_heading = 0  
        self.target_heading = 0   
        self.vehicle.setheading(self.current_heading)
        
        self.sensor_angles = [-75, -50, -30, -15, 0, 15, 30, 50, 75]
        
       
        self.distance_traveled = 0
        self.finished = False
        self.finish_time = 0
        self.collisions = 0
        self.near_misses = 0
        self.lane_changes = 0
        self.emergency_stops = 0
        self.total_decisions = 0
        self.safe_decisions = 0
        self.current_lane_y = start_y
        
        self.sensor_turtle = turtle.Turtle()
        self.sensor_turtle.hideturtle()
        self.sensor_turtle.color("cyan")
        self.sensor_turtle.pensize(1)
        self.sensor_turtle.penup()

    def scan_environment(self):
        
        #Simulate LIDAR/radar sensor array for obstacle detection.
        #Returns list of distance readings for each sensor angle
        
        readings = []
        car_x, car_y = self.vehicle.xcor(), self.vehicle.ycor()
        
        for angle in self.sensor_angles:
            sensor_heading = (self.current_heading + angle) % 360
            rad = math.radians(sensor_heading)
            min_dist = self.sensor_range
            for dist in range(1, int(self.sensor_range), 3):
                check_x = car_x + dist * math.cos(rad)
                check_y = car_y + dist * math.sin(rad)
                
                # Check if we've hit the track boundaries
                if not (-480 < check_x < 480 and -180 < check_y < 180):
                    min_dist = min(min_dist, dist)
                    break
                    
                # Check if we've hit any obstacles
                for obs_x, obs_y, r in obstacles:
                    if math.hypot(check_x - obs_x, check_y - obs_y) < r + 12:
                        min_dist = min(min_dist, dist)
                        break
                
                if min_dist < self.sensor_range:
                    break
            
            readings.append(min_dist)
        return readings

    def update_heading(self):
        diff = (self.target_heading - self.current_heading + 180) % 360 - 180
        
        if abs(diff) < CAR_TURN_RATE:
            # Close enough - snap to target
            self.current_heading = self.target_heading
        elif diff > 0:
            self.current_heading = (self.current_heading + CAR_TURN_RATE) % 360
        else:
            self.current_heading = (self.current_heading - CAR_TURN_RATE) % 360
        
        self.vehicle.setheading(self.current_heading)

    def move_forward(self):
        rad = math.radians(self.current_heading)
        old_x = self.vehicle.xcor()
        new_x = old_x + self.speed * math.cos(rad)
        new_y = self.vehicle.ycor() + self.speed * math.sin(rad)
        
        # Keep within track boundaries with safety margin
        margin = 20
        new_x = max(-480 + margin, min(480 - margin, new_x))
        new_y = max(-180 + margin, min(180 - margin, new_y))
        
        self.vehicle.goto(new_x, new_y)
        
        # Track actual forward progress
        if new_x > old_x:
            self.distance_traveled += (new_x - old_x)

    def calculate_lane_preference(self):
        if self.strategy == STRATEGY_CONSERVATIVE:
            # Stay in middle lane for maximum safety margins
            return 0
        elif self.strategy == STRATEGY_BALANCED:
            # Moderate lane changes when beneficial
            return random.choice([-30, 0, 30])
        else:  # AGGRESSIVE
            # Aggressively use all available lanes
            return random.choice([-60, -30, 0, 30, 60])

    def make_decision(self, sensor_readings):
        # obstacle avoidance and clear path nav modes
        # different strategies(values) for each AI type
        self.total_decisions += 1
        center_index = len(self.sensor_angles) // 2
        
        # Calculate obstacle influence on steering
        # This uses a weighted sensor fusion approach
        steering_force = 0
        obstacle_detected = False
        critical_situation = False
        
        for i, reading in enumerate(sensor_readings):
            if reading < self.reaction_distance:
                obstacle_detected = True
                # Mark as critical if very close to obstacle
                if reading < self.reaction_distance * 0.5:
                    critical_situation = True
                
                # Calculate steering influence from this sensor
                # - Angle weight: Sensors to the side push harder
                # - Distance weight: Closer obstacles push harder
                angle_weight = self.sensor_angles[i] / 75.0
                distance_weight = (self.reaction_distance - reading) / self.reaction_distance
                steering_force -= angle_weight * distance_weight * 1.2
        
        if obstacle_detected:
            # AVOIDANCE MODE
            avoidance_angle = steering_force * 50
            
            if self.strategy == STRATEGY_CONSERVATIVE:
                self.target_heading = (self.current_heading + avoidance_angle * 1.8) % 360
                front_clearance = sensor_readings[center_index]
                
                if critical_situation:
                    # Emergency stop, rarely happens
                    self.speed = CAR_MIN_SPEED
                    self.emergency_stops += 0.1
                    self.safe_decisions += 1
                elif front_clearance < self.reaction_distance:

                    self.speed = max(CAR_MIN_SPEED * 1.5, self.base_speed * 0.3)
                    self.safe_decisions += 1
                else:
                    self.speed = self.base_speed * 0.6
                    
            elif self.strategy == STRATEGY_BALANCED:
                self.target_heading = (self.current_heading + avoidance_angle * 1.2) % 360
                front_clearance = sensor_readings[center_index]
                
                if critical_situation:
                    self.speed = max(CAR_MIN_SPEED, self.base_speed * 0.4)
                    self.safe_decisions += 1
                elif front_clearance < self.reaction_distance * 0.8:
                    
                    self.speed = max(CAR_MIN_SPEED * 2, self.base_speed * 0.55)
                    self.safe_decisions += 1
                else:
                    self.speed = self.base_speed * 0.75
                    
            else:  
                self.target_heading = (self.current_heading + avoidance_angle * 0.85) % 360
                front_clearance = sensor_readings[center_index]
                
                if critical_situation and front_clearance < 15:
                    self.speed = max(CAR_MIN_SPEED * 2, self.base_speed * 0.6)
                elif front_clearance < self.reaction_distance * 0.6:
                    self.speed = max(CAR_MIN_SPEED * 3, self.base_speed * 0.75)
                else:
                    self.speed = self.base_speed * 0.92
                    
            # Track near misses (obstacles passed very closely)
            if sensor_readings[center_index] < 20:
                self.near_misses += 0.1
                
            # Check for actual collisions (too close to obstacle)
            if sensor_readings[center_index] < 8:
                self.collisions += 1
                self.speed = CAR_MIN_SPEED * 0.3
                
        else:
            #CLEAR PATH
            self.safe_decisions += 1
            target_x = 480  # Finish line location
            preferred_lane_y = self.calculate_lane_preference()
            dx = target_x - self.vehicle.xcor()
            dy = preferred_lane_y - self.vehicle.ycor()
            angle_to_target = math.degrees(math.atan2(dy, dx))
            
            # Strategy-specific path planning
            if self.strategy == STRATEGY_CONSERVATIVE:
                if abs(dy) > 40:
                    self.lane_changes += 0.05
                    self.target_heading = angle_to_target
                else:
                    self.target_heading = 0  # Straight ahead
                self.speed = self.base_speed
                
            elif self.strategy == STRATEGY_BALANCED:
                if abs(dy) > 30:
                    self.lane_changes += 0.05
                self.target_heading = angle_to_target * 0.7
                self.speed = self.base_speed
                
            else:  
                self.target_heading = angle_to_target * 0.9
                self.lane_changes += 0.03
                self.speed = self.base_speed

    def update(self, frame_count):
        #Main update loop
        #Called every frame to:
        #1. Scan environment with sensors
        #2. Make navigation decision
        #3. Update heading and position
        #4. Check for race completion
        if self.finished:
            return
            
        sensor_readings = self.scan_environment()
        
        self.make_decision(sensor_readings)
        
        self.update_heading()
        
        self.move_forward()
        
        if frame_count % 4 == 0:
            self.draw_sensors(sensor_readings)
        
        # Check if reached finish line
        if self.vehicle.xcor() >= 430 and not self.finished:
            self.finished = True
            self.finish_time = time.time() - race_start_time

    def draw_sensors(self, readings):
        self.sensor_turtle.clear()
        car_x, car_y = self.vehicle.xcor(), self.vehicle.ycor()
        
        for i, angle in enumerate(self.sensor_angles):
            # Color-code based on obstacle proximity
            if readings[i] < self.reaction_distance:
                self.sensor_turtle.color("red")
                self.sensor_turtle.pensize(2)
            elif readings[i] < self.reaction_distance * 1.5:
                self.sensor_turtle.color("yellow")
                self.sensor_turtle.pensize(2)
            else:
                self.sensor_turtle.color("cyan")
                self.sensor_turtle.pensize(1)
            
            self.sensor_turtle.goto(car_x, car_y)
            self.sensor_turtle.setheading(self.current_heading + angle)
            self.sensor_turtle.pendown()
            self.sensor_turtle.forward(readings[i])
            self.sensor_turtle.penup()

    def get_safety_score(self):
        
        #safety performance score.
        #penalty for collisions 
        if self.total_decisions == 0:
            return 100
        safe_ratio = (self.safe_decisions / self.total_decisions) * 100
        penalty = (self.collisions * 20) + (self.near_misses * 2)
        return max(0, safe_ratio - penalty)

    def get_efficiency_score(self):
        
        if self.finish_time == 0:
            return 0
        base_score = (self.distance_traveled / self.finish_time) * 10
        penalty = (self.emergency_stops * 5) + (self.lane_changes * 0.5)
        return max(0, base_score - penalty)


# Create vehicles
vehicles = [
    AutonomousVehicle("blue", STRATEGY_CONSERVATIVE, 100, "SafeDrive-1"),
    AutonomousVehicle("green", STRATEGY_BALANCED, 0, "AutoPilot-2"),
    AutonomousVehicle("darkorange", STRATEGY_AGGRESSIVE, -100, "SpeedMax-3")
]

# Race control variables
race_start_time = 0
race_in_progress = True
frame_count = 0

def update_race_info():
    
    #Update all race information displays.
    #
    #Shows three sections:
    #1. Race progress for each vehicle
    #2. Current race status
    #3. Performance statistics
    
    # Update left panel - race progress
    info_display.clear()
    info_display.goto(-580, -490)
    
    info_text = "RACE PROGRESS\n\n"
    
    for vehicle in vehicles:
        # Calculate completion percentage
        progress = min(100, (vehicle.distance_traveled / (RACE_DISTANCE * 2.2)) * 100)
        status = "[FINISHED]" if vehicle.finished else f"{progress:.1f}%"
        time_text = f"Time: {vehicle.finish_time:.2f}s" if vehicle.finished else f"Speed: {vehicle.speed:.1f}"
        
        info_text += (
            f"{vehicle.car_name}\n"
            f"  Strategy: {vehicle.strategy}\n"
            f"  Progress: {status}\n"
            f"  {time_text}\n\n"
        )
    
    info_display.write(info_text, font=("Courier", 12, "bold"), align="left")
    
    # Update right panel - statistics
    stats_display.clear()
    stats_display.goto(350, -520)
    
    stats_text = "PERFORMANCE STATS\n\n"
    for vehicle in vehicles:
        stats_text += (
            f"{vehicle.car_name}:\n"
            f"  Collisions: {vehicle.collisions}\n"
            f"  Near misses: {int(vehicle.near_misses)}\n"
            f"  E-stops: {int(vehicle.emergency_stops)}\n"
            f"  Safety: {vehicle.get_safety_score():.1f}\n\n"
        )
    
    stats_display.write(stats_text, font=("Courier", 12, "normal"), align="left")

title = turtle.Turtle()
title.hideturtle()
title.color("darkblue")
title.penup()
title.goto(0, -280)
title.write(
    "AUTONOMOUS VEHICLE AI STRATEGIES - 400m RACE\n"
    "Watch how different AI approaches handle obstacles and make decisions",
    font=("Arial", 11, "bold"),
    align="center"
)

# Main race loop
print("\n" + "="*60)
print("   AUTONOMOUS VEHICLE AI STRATEGIES RACE - 400m")
print("="*60)
print("\nRace Started! Watch how different AI strategies perform:\n")
print("CONSERVATIVE (Blue) - Safety-First Approach")
print("   - Longer sensor range, slower speeds")
print("   - Strong obstacle avoidance, minimal risk-taking")

print("BALANCED (Green) - Industry Standard")
print("   - Moderate speed and safety balance")
print("   - Adaptive obstacle avoidance")

print("AGGRESSIVE (Orange) - Speed-Optimized")
print("   - Higher speeds, shorter sensor range")
print("   - Minimal avoidance, efficiency-focused")

print("="*60)

race_start_time = time.time()

try:
    while race_in_progress:
        frame_count += 1
        
        # Update all vehicles
        for vehicle in vehicles:
            vehicle.update(frame_count)
        
        # Update displays
        update_race_info()
        
        # Check if all vehicles have finished
        if all(vehicle.finished for vehicle in vehicles):
            race_in_progress = False
            
            # Determine winner
            winner = min(vehicles, key=lambda v: v.finish_time if v.finished else float('inf'))
            
            # Display race completion message
            status_display.clear()
            status_display.write(
                f"RACE COMPLETE!\n"
                f"Winner: {winner.car_name}\n"
                f"Strategy: {winner.strategy}\n"
                f"Time: {winner.finish_time:.2f} seconds",
                font=("Arial", 14, "bold"),
                align="center"
            )
            
            # Print race summary
            print("\n" + "="*60)
            print("   RACE RESULTS & ANALYSIS")
            print("="*60)
            for i, vehicle in enumerate(sorted(vehicles, key=lambda v: v.finish_time), 1):
                print(f"\n{i}. {vehicle.car_name} ({vehicle.strategy})")
                print(f"   Finish Time: {vehicle.finish_time:.2f}s")
                print(f"   Collisions: {vehicle.collisions}")
                print(f"   Near Misses: {int(vehicle.near_misses)}")
                print(f"   Emergency Stops: {int(vehicle.emergency_stops)}")
                print(f"   Safety Score: {vehicle.get_safety_score():.1f}/100")
                print(f"   Efficiency Score: {vehicle.get_efficiency_score():.1f}")
            
            print("\n" + "="*60)
            print("   AI STRATEGY INSIGHTS:")
            print("="*60)
            print("- CONSERVATIVE: Prioritizes passenger safety and regulatory")
            print("  compliance. Slower but very safe - ideal for public trust.")
            print("\n- BALANCED: Industry standard balancing speed and safety.")
            print("  Best for real-world deployment with diverse conditions.")
            print("\n- AGGRESSIVE: Optimizes for efficiency and speed.")
            print("  Higher risk but faster - needs more AI refinement.")
            print("="*60 + "\n")
        
        # Update screen
        wn.update()
        
        # Control frame rate
        time.sleep(0.1)

except turtle.Terminator:
    # Handle window being closed
    pass
finally:
    #  (relatively) Clean shutdown
    try:
        wn.bye()
    except:
        pass