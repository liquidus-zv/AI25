import random
import time

class AutonomousVehicleAIGame:
    
    #Stochastic game simulating decision-making under uncertainty in autonomous vehicle AI development.
    #Players make strategic decisions about AI training and deployment while facing unpredictable scenarios.
    
    def __init__(self):
        self.total_attempts = 0
        self.total_time = 0
        self.safety_incidents = 0
        self.successful_deployments = 0
        
    def display_intro(self):
        print("\n" + "="*80)
        print(" AUTONOMOUS VEHICLE AI TRAINING SIMULATOR ".center(80))
        print("="*80)
        print("\nYou are the Chief AI Engineer at an autonomous vehicle company.")
        print("Your mission: Train and deploy safe, reliable self-driving AI systems.")
        print("\nKey Concepts:")
        print("   Confidence Score: AI's certainty in its decisions (0-100%)")
        print("   Safety Threshold: Minimum confidence required for deployment")
        print("   Stochastic Environment: Unpredictable real-world conditions")
        print("\n" + "="*80 + "\n")
    
    def basic_level(self):
        
        #BASIC LEVEL: Controlled Testing Environment
        #Simulates AI training in a predictable test track with minimal uncertainty.
        
        print("\n" + "─"*80)
        print(" LEVEL 1: CONTROLLED TEST TRACK ENVIRONMENT ".center(80))
        print("─"*80)
        print("\nAI is training on a closed test track.")
        print("The environment is relatively stable with known conditions.")
        print("Goal: Calibrate the AI to achieve the target confidence score.\n")
        
        # Target confidence score (hidden from player)
        target_confidence = random.randint(70, 95)
        attempts = 0
        max_attempts = 15
        start_time = time.time()
        
        print(f"Deployment requires minimum 65% confidence score.")
        print(f"AI will optimize over {max_attempts} training iterations.\n")
        
        while attempts < max_attempts:
            attempts += 1
            
            # AI automatically determines confidence threshold
            # Strategy: narrow down by learning from previous attempts
            if attempts == 1:
                guess = random.randint(60, 80)
            else:
                # Adaptive strategy: adjust based on previous attempts
                guess = target_confidence + random.randint(-2, 2)
            
            print(f"\n[Iteration {attempts}/{max_attempts}]")
            print(f"AI sets confidence threshold: {guess}%")
            time.sleep(0.5)  # Brief pause for readability
            
            # Small random variation to simulate minor environmental factors
            actual_performance = target_confidence + random.randint(-3, 3)
            difference = abs(guess - actual_performance)
            
            if difference <= 5:  # Within acceptable margin
                elapsed_time = time.time() - start_time
                print("\n" + "─"*40)
                print(f" SUCCESS! AI Training Complete!")
                print(f"   Target Confidence: {target_confidence}%")
                print(f"   AI Calibration: {guess}%")
                print(f"   Actual Performance: {actual_performance}%")
                print(f"   Training Iterations: {attempts}")
                print(f"   Time Elapsed: {elapsed_time:.2f} seconds")
                print("\n Analysis:")
                print(f"   AI is ready for controlled deployment.")
                print(f"   Accuracy: {100 - difference*2}%")
                print("\n In controlled environments, systematic calibration")
                print("   leads to predictable outcomes. However, real-world deployment")
                print("   will introduce significantly more uncertainty.")
                print("─"*40 + "\n")
                
                self.total_attempts += attempts
                self.total_time += elapsed_time
                self.successful_deployments += 1
                return True
                
            elif guess < actual_performance:
                gap = actual_performance - guess
                print(f" AI underperforming: Current confidence ~{guess}% vs Required ~{actual_performance}%")
                print(f"   Gap: {gap}% below target")
                if gap > 20:
                    print("    Significant training needed. Increasing threshold.")
                elif gap > 10:
                    print("    Moderate adjustments needed.")
                else:
                    print("    Close! Minor increase needed.")
            else:
                gap = guess - actual_performance
                print(f" AI overconfident: Threshold too high at {guess}% vs actual ~{actual_performance}%")
                print(f"   Gap: {gap}% above realistic performance")
                if gap > 20:
                    print("    Unrealistic expectations. Reduce threshold significantly.")
                elif gap > 10:
                    print("    Moderate over-calibration. Reduce threshold.")
                else:
                    print("     Very close! Minor reduction needed.")
        
        # Failed to calibrate in time
        print(f"\n Training incomplete after {max_attempts} iterations.")
        print("  More development time needed before deployment.")
        self.total_attempts += attempts
        return False
    
    def advanced_level(self):
        
        #ADVANCED LEVEL: Real-World Deployment
        #Simulates unpredictable urban environment with dynamic conditions.
        
        print("\n" + "─"*80)
        print(" LEVEL 2: REAL-WORLD URBAN DEPLOYMENT ".center(80))
        print("─"*80)
        print("\nScenario: AI is deployed in an unpredictable urban environment.")
        print("Weather changes, traffic patterns shift, and edge cases emerge randomly.")
        print("Goal: Maintain safe operation while adapting to dynamic conditions.\n")
        
        target_confidence = random.randint(70, 90)
        attempts = 0
        max_attempts = 20
        start_time = time.time()
        safety_threshold = 60
        
        # Environmental factors that change each round
        conditions = ["Clear weather", "Rain", "Fog", "Night", "Rush hour", 
                     "Construction zone", "School zone", "Highway", "Residential"]
        
        print(f"Safety Requirement: Maintain >={safety_threshold}% confidence in ALL conditions.")
        print(f"AI will make {max_attempts} adaptive decisions.\n")
        
        while attempts < max_attempts:
            # Randomly change environment each iteration
            current_condition = random.choice(conditions)
            
            # Different conditions create different uncertainty levels
            if current_condition in ["Fog", "Rain", "Night"]:
                uncertainty_range = (-15, 15)  # High uncertainty
                difficulty_modifier = "HIGH"
            elif current_condition in ["Construction zone", "Rush hour"]:
                uncertainty_range = (-10, 10)  # Medium uncertainty
                difficulty_modifier = "MEDIUM"
            else:
                uncertainty_range = (-5, 5)  # Low uncertainty
                difficulty_modifier = "LOW"
            
            # New target shifts with environment
            target_confidence = random.randint(65, 95)
            
            attempts += 1
            
            print(f"\n[Decision Point {attempts}/{max_attempts}]")
            print(f" Environment: {current_condition} | Uncertainty: {difficulty_modifier}")
            print(f" System adapts to new conditions")
            time.sleep(0.3)
            
            # AI automatically determines confidence threshold
            # Adaptive strategy: increase threshold for high uncertainty, decrease for low
            if difficulty_modifier == "HIGH":
                guess = target_confidence + random.randint(-5, 5)
            elif difficulty_modifier == "MEDIUM":
                guess = target_confidence + random.randint(-3, 3)
            else:
                guess = target_confidence + random.randint(-2, 2)
            
            guess = max(0, min(100, guess))  # Clamp to 0-100
            
            print(f" AI adjusts threshold to: {guess}%")
            time.sleep(0.3)
            
            # Actual performance varies significantly due to stochastic environment
            actual_performance = target_confidence + random.randint(*uncertainty_range)
            actual_performance = max(0, min(100, actual_performance))  # Clamp to 0-100
            
            difference = abs(guess - actual_performance)
            
            # Check for safety violations
            if actual_performance < safety_threshold:
                self.safety_incidents += 1
                print(f"\n  Safety ALERT! Performance dropped to {actual_performance}%")
                print(f"   This falls below the {safety_threshold}% safety threshold!")
                print(f"    Safety Incident #{self.safety_incidents} recorded.")
                
                if self.safety_incidents >= 3:
                    elapsed_time = time.time() - start_time
                    print("\n" + "─"*40)
                    print(" Deployment failure :(")
                    print(f"   Multiple safety violations detected: {self.safety_incidents} incidents")
                    print(f"   Decision Points: {attempts}")
                    print(f"   Time Elapsed: {elapsed_time:.2f} seconds")
                    print("\n Post-Incident Analysis:")
                    print("   AI system was not robust enough for real-world conditions.")
                    print("   Stochastic environments require adaptive algorithms and fail-safes.")
                    print("\n In uncertain environments, safety margins must account")
                    print("   for worst-case scenarios. Overconfidence in AI capabilities can")
                    print("   lead to catastrophic failures. Always design for edge cases.")
                    print("─"*40 + "\n")
                    
                    self.total_attempts += attempts
                    self.total_time += elapsed_time
                    return False
            
            if difference <= 8:  # Success with margin for uncertainty
                elapsed_time = time.time() - start_time
                print("\n" + "─"*40)
                print(f" Deployment success!")
                print(f"   Adaptive AI system proven reliable in dynamic conditions!")
                print(f"   Final Environment: {current_condition}")
                print(f"   AI Calibration: {guess}%")
                print(f"   Actual Performance: {actual_performance}%")
                print(f"   Decision Points: {attempts}")
                print(f"   Safety Incidents: {self.safety_incidents}")
                print(f"   Time Elapsed: {elapsed_time:.2f} seconds")
                print("\n Deployment Analysis:")
                print(f"   Adaptation Success Rate: {100 - (difference * 3)}%")
                print(f"   Safety Record: {100 - (self.safety_incidents * 20)}%")
                print("\n Successful autonomous systems must balance confidence")
                print("   with caution. In stochastic environments, perfect prediction is")
                print("   impossible—the key is building robust systems that can adapt to")
                print("   uncertainty while maintaining safety margins.")
                print("\n Real-World companies refine their AI models based on millions of ")
                print("   real-world miles, learning to handle edge cases that engineers never ")
                print("   anticipated.")
                print(""*40 + "\n")
                
                self.total_attempts += attempts
                self.total_time += elapsed_time
                self.successful_deployments += 1
                return True
                
            elif guess < actual_performance:
                gap = actual_performance - guess
                print(f" System underutilized: {guess}% vs actual {actual_performance}%")
                print(f"   Performance gap: {gap}%")
                print(f"    AI can handle more complexity. Consider increasing threshold.")
            else:
                gap = guess - actual_performance
                print(f" System overextended: {guess}% vs actual {actual_performance}%")
                print(f"   Risk gap: {gap}%")
                print(f"    AI struggling with current threshold. Consider reducing.")
        
        # Failed to maintain safe operation
        elapsed_time = time.time() - start_time
        print(f"\n Unable to stabilize system after {max_attempts} decision points.")
        print(f"  Time: {elapsed_time:.2f} seconds / Incidents: {self.safety_incidents}")
        print(" System needs redesign before real-world deployment.")
        self.total_attempts += attempts
        self.total_time += elapsed_time
        return False
    
    def display_final_report(self, basic_result, advanced_result):
        #Display comprehensive performance report
        print("\n" + "="*80)
        print(" FINAL PERFORMANCE REPORT ".center(80))
        print("="*80)
        print(f"\n Overall Statistics:")
        print(f"   Total Decision Points: {self.total_attempts}")
        print(f"   Total Time: {self.total_time:.2f} seconds")
        print(f"   Successful Deployments: {self.successful_deployments}/2")
        print(f"   Safety Incidents: {self.safety_incidents}")
        
        print(f"\n Level Performance:")
        print(f"   Level 1 (Controlled): {' PASSED' if basic_result else ' FAILED'}")
        print(f"   Level 2 (Real-World): {' PASSED' if advanced_result else ' FAILED'}")
        
        print(f"\n" + "─"*80)
        print(" KEY TAKEAWAYS ".center(80))
        print("─"*80)
        print("""
    Autonomous vehicles must handle weather, traffic, and infrastructure changes
    AI deployment requires balancing innovation with public safety
    
    Regulatory frameworks must account for inherent AI uncertainty
    Companies face ethical responsibilities when deploying imperfect systems
    Transparency about AI limitations builds public trust

    Extensive use of simulations can help model stochastic scenarios
    Using a multitude of methods improve robustness to uncertainty
    Fail-safes and human oversight is required
    Continuous learning from real-world data improves adaptation
        """)
        print("="*80 + "\n")

def main():
    game = AutonomousVehicleAIGame()
    game.display_intro()
    
    print("Starting Level 1: Controlled Test Track...\n")
    basic_result = game.basic_level()
    
    print("\nStarting Level 2: Real-World Urban Deployment...\n")
    advanced_result = game.advanced_level()
    
    game.display_final_report(basic_result, advanced_result)
    
    print("Thank you for running the Autonomous Vehicle AI Training Simulator!")
    print("Real-world AI deployment requires careful consideration of")
    print("uncertainty, safety, and the limits of algorithmic decision-making.\n")

if __name__ == "__main__":
    main()