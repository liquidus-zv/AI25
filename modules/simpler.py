import random
import time
import sqlite3
import matplotlib.pyplot as plot


class cruiseControl:
    def __init__(self):
        # Random initial conditions
        self.current_speed = random.randint(20, 70)
        self.desired_speed = random.randint(25, 80)
        
        self.distance_travelled = 0.0
        self.fuel_used = 0.0
        self.start_time = time.time()
        
        # how far off from desired speed is acceptable
        self.speed_tolerance = 0
        
        self.loop_count = 0
        self.change_interval = random.randint(5, 10)  # first interval

        # set up db
        conn = sqlite3.connect("SRagent_db")
        cur = conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS speed_log
                        (loop_id INTEGER, desired REAL, current REAL)''')
        cur.execute("DELETE FROM speed_log")  # clear old logs
        conn.commit()
        cur.close()
        conn.close()

        # also store in Python for plotting
        self.history = []

    def throttleControl(self):
        self.loop_count += 1

        # change desired speed every 5–10 loops
        if self.loop_count % self.change_interval == 0:
            self.desired_speed = random.randint(25, 80)
            print(f"\n>>> New Desired Speed set to: {self.desired_speed} mph")
            # reset interval
            self.change_interval = random.randint(5, 10)


        self.throttleAction()

        # log to db and history
        self.log_speed()

    def throttleAction(self):
        print(f"\n--- Cruise Control Dashboard ---")
        print(f" Current Speed: {self.current_speed} mph")
        print(f" Desired Speed: {self.desired_speed} mph")

        # Speed adjustments
        if self.current_speed < self.desired_speed - self.speed_tolerance:
            accel = min(5, self.desired_speed - self.current_speed)
            self.current_speed += accel
            print(f" Action: Accelerating by {accel} mph to {self.current_speed} mph")
        elif self.current_speed > self.desired_speed + self.speed_tolerance:
            decel = min(5, self.current_speed - self.desired_speed)
            self.current_speed -= decel
            print(f" Action: Decelerating by {decel} mph to {self.current_speed} mph")
        else:
            print(" Action: Maintaining current speed.")

        # Update distance 
        self.distance_travelled += self.current_speed / 3600.0 * 2  # 2-second step
        # Estimate fuel use
        self.fuel_used += (self.current_speed / 30.0) * 0.01  

        # Time elapsed
        elapsed = time.time() - self.start_time

        print(f" Distance Travelled: {self.distance_travelled:.2f} miles")
        print(f" Fuel Used:          {self.fuel_used:.3f} gallons")
        print(f" Time Elapsed:       {elapsed:.1f} seconds")
            

    # Log speed data to sqlite database
    def log_speed(self):
        conn = sqlite3.connect("SRagent_db")
        cur = conn.cursor()
        cur.execute("INSERT INTO speed_log VALUES (?, ?, ?)",
                    (self.loop_count, self.desired_speed, self.current_speed))
        conn.commit()
        cur.close()
        conn.close()

        # also store in Python list
        self.history.append((self.loop_count, self.desired_speed, self.current_speed))

    def make_chart(self):
        loops = [h[0] for h in self.history]
        desired = [h[1] for h in self.history]
        current = [h[2] for h in self.history]

        plot.figure(figsize=(10,5))
        plot.plot(loops, desired, label="Desired Speed", linestyle="--")
        plot.plot(loops, current, label="Current Speed", marker="o")
        plot.xlabel("Loop")
        plot.ylabel("Speed (mph)")
        plot.title("Cruise Control Simulation")
        plot.legend()
        plot.grid(True)
        plot.show()

    def show_speed_log(self):
        conn = sqlite3.connect("SRagent_db")
        cur = conn.cursor()

        cur.execute("SELECT * FROM speed_log")
        rows = cur.fetchall()

        print("\n--- Speed Log Table from sql db ---")
        print(" Loop | Desired | Current ")
        print("-" * 30)
        for row in rows:
            print(f"{row[0]:>4} | {row[1]:>7.2f} | {row[2]:>7.2f}")

        cur.close()
        conn.close()


def main_menu():
    """Main entry point for cruise control simulation"""
    agent = cruiseControl()

    print("\n--- Cruise Control Simulation ---")
    while True:
        # Run 20 loops automatically
        for i in range(20):
            agent.throttleControl()
            time.sleep(1)  # delay between loops
        
        # After 20 loops, ask user
        n = input("\n Press Enter to run 20 more, 'q' to quit, 'c' for chart: ")
        if n.strip().lower() == 'q':
            print("Simulation ended. Drive safely!")
            agent.show_speed_log()
            break
        elif n.strip().lower() == 'c':
            agent.make_chart()
            agent.show_speed_log()
            break


if __name__ == "__main__":
    main_menu()
