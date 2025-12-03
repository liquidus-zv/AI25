import fitz     # PyMuPDF
import pyttsx3  # TTS
import re       # regex for OBD2 code validation
import sys      # sys.exit
import json     # JSON handling

class autobot:
    def __init__(self):
        self.voice = None
        self.set_voice()
        
        self.sections = {
            1: ("Search OBD2 Code", self.obd2_search),
            2: ("Common OBD2 Codes", self.common_obd2_codes),
            3: ("Troubleshooting Tree", self.troubleshooting_tree_loop),
            4: ("Exit", self.exit_program)
        }

        # Configurable file path
        troubleshooting_json_path = "modules/troubleshooting_tree.json"

        # Load troubleshooting tree from JSON filepath
        self.troubleshooting_tree = self.load_troubleshooting_tree(troubleshooting_json_path)

        self.current_screen = "start"
        self.history = ["start"]

    # Main menu loop
    def main_menu(self):
        while True:
            self.speak("\nWelcome to Autobot, let's troubleshoot your vehicle!")
            # loop through sections dict and print options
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

    # TTS settings, for available female voices
    def set_voice(self):
        try:
            self.voice = pyttsx3.init()
            self.voice.setProperty('rate', 150)  # Adjust speech rate
            voices = self.voice.getProperty("voices")
            female_keywords = ["zira", "samantha", "female", "eva", "hazel"]
            for v in voices:
                if any(keyword in v.name.lower() for keyword in female_keywords):
                    self.voice.setProperty("voice", v.id)
                    return
            self.voice.setProperty("voice", voices[0].id)
        except Exception as e:
            print(f"Failed to initialize TTS: {e}")
            self.voice = None

    def speak(self, text):
        print(text)
        # TTS with error handling - reinitialize for each call
        if self.voice is None:
            return
        
        try:
            # Clear any pending speech
            self.voice.stop()
            
            # Queue and speak the text
            self.voice.say(text)
            self.voice.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
            # Try to reinitialize on error
            try:
                self.set_voice()
            except:
                pass

    # Load troubleshooting tree from JSON file
    def load_troubleshooting_tree(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data
        except Exception as e:
            self.speak(f"Failed to load troubleshooting tree: {e}")
            sys.exit(1)

    # Main loop for navigating the troubleshooting tree
    def troubleshooting_tree_loop(self):
        while True:
            node = self.troubleshooting_tree.get(self.current_screen)

            # If node is invalid (for whatever reason), return to start
            if not node:
                self.speak(f"Error: section '{self.current_screen}' not found. Returning to start.")
                self.current_screen = "start"
                self.history = ["start"]
                continue

            #read title of current json node aloud
            self.speak(f"\n{node.get('title', 'Menu')}\n")

            # If there's a solution, read it aloud
            if 'solution' in node:
                self.speak(node['solution'])

            # If no options, end the loop
            options = node.get('options', {})
            if not options:
                self.speak("No further options available. Exiting.")
                break

            # Display options
            for key, (desc, _) in options.items():
                self.speak(f"{key}: {desc}")

            self.speak("Type the option number, or 'b' to go back.")
            choice = input("Select option: ").strip()

            # Handle 'back' option
            if choice.lower() == 'b':
                if len(self.history) > 1:
                    self.history.pop()
                    self.current_screen = self.history[-1]
                    continue
                else:
                    self.speak("Already at main menu.")
                    continue

            if choice not in options:
                self.speak("Invalid option, please try again.")
                continue

            _, next_node = options[choice]

            # Exit tree option
            if next_node == "exit":
                self.speak("Exiting troubleshooting. Returning to main menu.")
                break

            # Normal navigation within tree
            self.history.append(next_node)
            self.current_screen = next_node

    # regex validation for OBD2 code
    def validate_obd2_code(self, code):
        pattern = r"^[PBCU][0-9]{4}$"
        return re.match(pattern, code.upper()) is not None

    # search OBD2 code in PDF
    def search_obd2_code(self, code, pdf_path="modules/OBD2_Codes.pdf"):
        try:
            doc = fitz.open(pdf_path)
            code = code.upper()
            pattern = re.compile(rf"{code}(.*?)(?=[PBCU][0-9]{{4}}\b)", re.DOTALL)

            for page in doc:
                text = page.get_text()
                match = pattern.search(text)
                if match:
                    result = f"{code}:\n{match.group(1).strip()}"
                    return result

            return f"No information found for code {code}."
        except Exception as e:
            return f"Error accessing PDF: {str(e)}"

    # OBD2 code search interface
    def obd2_search(self):
        self.speak("Enter the OBD2 code you want to search for:")
        code = input("Code: ").strip()
        if not self.validate_obd2_code(code):
            self.speak("Invalid OBD2 code format. It should look like P0300.")
            return
        result = self.search_obd2_code(code)
        self.speak(result)

    # Just list some common OBD2 codes
    def common_obd2_codes(self):
        codes = {
            "P0171": "System Too Lean (Bank 1)",
            "P0300": "Random/Multiple Cylinder Misfire Detected",
            "P0420": "Catalyst System Efficiency Below Threshold",
            "P0442": "Evaporative Emission System Leak Detected",
            "P0455": "Evaporative Emission System Leak Detected (large)",
            "P0128": "Coolant Thermostat (Coolant Temperature Below Thermostat Regulating Temperature)"
        }
        self.speak("Here are some common OBD2 codes:")
        for code, desc in codes.items():
            self.speak(f"{code}: {desc}")
        self.speak("You can search for more codes using the OBD2 Code Search option.")

    def exit_program(self):
        self.speak("Goodbye! Drive safe.")
        sys.exit()


if __name__ == "__main__":
    bot = autobot()
    bot.main_menu()
