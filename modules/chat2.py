import pyttsx3  # TTS
import sys      # sys.exit
import json     # JSON handling

voice = pyttsx3.init()

class CorneringBot:
    def __init__(self):
        self.set_voice()
        
        self.sections = {
            1: ("Diagnose Handling Issue", self.diagnosis_tree_loop),
            2: ("Common Handling Issues", self.common_issues),
            3: ("Update Track Conditions", self.ask_conditions),
            4: ("Exit", self.exit_program)
        }

        diagnosis_json_path = "C:\\Users\\archi\OneDrive\Desktop\Coding\Py\cornering_Tree.json"
        self.diagnosis_tree = self.load_diagnosis_tree(diagnosis_json_path)

        self.current_screen = "start"
        self.history = ["start"]
        self.user_conditions = {}

    def main_menu(self):
        while True:
            self.speak("\nWelcome to CorneringBot, let's troubleshoot your handling issues!")
            for key, (desc, _) in self.sections.items():
                print(f"{key}. {desc}")

            choice = input("Enter a number: ").strip()

            if not choice.isdigit():
                self.speak("Please enter a valid number.")
                continue

            choice = int(choice)
            if choice not in self.sections:
                self.speak("Invalid selection. Try again.")
                continue

            description, action = self.sections[choice]
            self.speak(f"You selected: {description}")
            action()

    def set_voice(self):
        voices = voice.getProperty("voices")
        female_keywords = ["zira", "samantha", "female", "eva", "hazel"]
        for v in voices:
            if any(keyword in v.name.lower() for keyword in female_keywords):
                voice.setProperty("voice", v.id)
                return
        voice.setProperty("voice", voices[0].id)

    def speak(self, text):
        print(text)
        try:
            voice.say(text)
            voice.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")

    def load_diagnosis_tree(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data
        except Exception as e:
            self.speak(f"Failed to load diagnosis tree: {e}")
            sys.exit(1)

    def ask_conditions(self):
        self.speak("Let's set or update track conditions.")
        wet = input("Is the track wet or dry? (wet/dry): ").strip().lower()
        temp = input("Track temperature (cold/normal/hot): ").strip().lower()
        debris = input("Any debris or dirt on track? (yes/no): ").strip().lower()
        tires = input("Tire wear condition (fresh/worn): ").strip().lower()

        self.user_conditions = {
            "wet": wet,
            "temperature": temp,
            "debris": debris,
            "tires": tires
        }
        self.speak("Conditions saved. Diagnosis will consider these factors.")

    def condition_match(self, factor_key, factor_detail):
        factor_text = factor_detail.lower()
        for cond_key, cond_value in self.user_conditions.items():
            if cond_value in factor_text:
                return True
        return False

    def diagnosis_tree_loop(self):
        if not self.user_conditions:
            self.ask_conditions()

        while True:
            node = self.diagnosis_tree.get(self.current_screen)

            if not node:
                self.speak(f"Error: section '{self.current_screen}' not found. Returning to start.")
                self.current_screen = "start"
                self.history = ["start"]
                continue

            self.speak(f"\n{node.get('title', 'Menu')}\n")

            if 'solution' in node:
                self.speak(node['solution'])

            if 'factors' in node:
                relevant = []
                others = []
                for key, detail in node['factors'].items():
                    if self.condition_match(key, detail):
                        relevant.append((key, detail))
                    else:
                        others.append((key, detail))

                if relevant:
                    self.speak("Relevant factors under current conditions:")
                    for key, detail in relevant:
                        self.speak(f"- {key.replace('_',' ').title()}: {detail}")

                if others:
                    self.speak("Other possible factors:")
                    for key, detail in others:
                        self.speak(f"- {key.replace('_',' ').title()}: {detail}")

            options = node.get('options', {})
            if not options:
                self.speak("No further options available. Exiting diagnosis.")
                break

            for key, (desc, _) in options.items():
                self.speak(f"{key}: {desc}")

            self.speak("Type the option number, 'b' to go back, or 'u' to update conditions.")
            choice = input("Select option: ").strip()

            if choice.lower() == 'b':
                if len(self.history) > 1:
                    self.history.pop()
                    self.current_screen = self.history[-1]
                    continue
                else:
                    self.speak("Already at main menu.")
                    continue

            if choice.lower() == 'u':
                self.ask_conditions()
                continue

            if choice not in options:
                self.speak("Invalid option, please try again.")
                continue

            _, next_node = options[choice]

            if next_node == "exit":
                self.speak("Exiting diagnosis. Returning to main menu.")
                break

            self.history.append(next_node)
            self.current_screen = next_node

    def common_issues(self):
        issues = {
            "Understeer": "Front tires lose grip; car resists turning.",
            "Oversteer": "Rear tires lose grip; car rotates more than intended.",
            "Corner Entry Understeer": "Too much speed or late braking shifts weight forward.",
            "Mid-Corner Oversteer": "Throttle or balance shifts traction rearward.",
            "Corner Exit Understeer": "Too much throttle unloads front tires."
        }
        self.speak("Here are some common handling issues:")
        for issue, desc in issues.items():
            self.speak(f"{issue}: {desc}")
        self.speak("Use the Diagnosis option to explore solutions.")

    def exit_program(self):
        self.speak("Goodbye! Drive safe and stay balanced!")
        sys.exit()


if __name__ == "__main__":
    bot = CorneringBot()
    bot.main_menu()
