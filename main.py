import tkinter as tk
from tkinter import ttk, scrolledtext
import sys
import threading
import queue

class AutoAISuite:
    def __init__(self, root):
        self.root = root
        self.root.title("Automotive AI Suite - Integrated Dashboard")
        self.root.geometry("1600x900")
        self.root.configure(bg='#1e1e1e')
        
        self.modules = {
            "Autobot": {
                "description": "Automotive troubleshooting chatbot",
                "file": "chatbotAuto_rev2.py",
                "function": self.run_chatbotAuto_rev2
            },
            "CorneringBot": {
                "description": "Diagnose and troubleshoot vehicle cornering performance issues",
                "file": "chat2.py", 
                "function": self.run_CorneringBot
            },
            "Cruise Control": {
                "description": "Cruise Control Simulation Module",
                "file": "simpler.py",
                "function": self.run_cruiseControl
            },
            "Car Recommender": {
                "description": "Recommend cars based on user preferences and data set",
                "file": "vehicleSearch.py",
                "function": self.run_CarRecommender
            },
            "KNN Regressor": {
                "description": "KNN-based MPG prediction and analysis",
                "file": "kNNreg.py",
                "function": self.run_mpgRegressor
            },
            "Analyst": {
                "description": "PDF document analysis with sentiment analysis",
                "file": "analyst.py",
                "function": self.run_Local_files_scraper
            },
            "carSnake": {
                "description": "Autonomous car obstacle avoidance simulation",
                "file": "carSnake.py",
                "function": self.run_carSnake
            },
            "raceCar": {
                "description": "Racing car simulation game",
                "file": "raceCar.py",
                "function": self.run_raceCar
            },
            "Chess": {
                "description": "Chess game simulation with automotive principles",
                "file": "cheese2.py",
                "function": self.run_cheese2
            },
            "AI car training game": {
                "description": "AI car training game using stochastic methods",
                "file": "stochasticGame1.py",
                "function": self.run_stochasticGame
            }
        }
        
        self.create_dashboard()
        # Shared queue for passing input from GUI to modules (when active)
        self.module_input_queue = None
        # Queue of callables to be run by the main-thread GUI loop to avoid cross-thread Tk calls
        self.gui_event_queue = queue.Queue()
        # Start processing the GUI event queue
        self.root.after(100, self.process_gui_event_queue)

    def process_gui_event_queue(self):
        # Process queued GUI callables on the main thread
        try:
            while not self.gui_event_queue.empty():
                func, args, kwargs = self.gui_event_queue.get_nowait()
                try:
                    func(*args, **kwargs)
                except Exception:
                    pass
        except Exception:
            pass
        # Schedule again
        try:

            self.root.after(100, self.process_gui_event_queue)
        except Exception:
            # If we can't schedule, just exit; mainloop might not be running (tests)
            pass

    def schedule_gui(self, func, *args, **kwargs):
        # Schedule a GUI callable to run on the main thread.
        # If we are on the main thread, call directly. Otherwise, add to queue.
        if threading.current_thread() == threading.main_thread():
            func(*args, **kwargs)
        else:
            self.gui_event_queue.put((func, args, kwargs))
        
    def create_dashboard(self):
        # Header
        header = tk.Frame(self.root, bg='#2d2d2d', height=80)
        header.pack(fill='x', padx=10, pady=10)
        
        title = tk.Label(header, text="AUTOMOTIVE AI SUITE", 
                        font=('Arial', 24, 'bold'), 
                        bg='#2d2d2d', fg='#00ff00')
        title.pack(pady=20)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#1e1e1e')
        main_container.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Left panel - Module buttons
        left_panel = tk.Frame(main_container, bg='#2d2d2d', width=300)
        left_panel.pack(side='left', fill='y', padx=(0,10))
        left_panel.pack_propagate(False)
        
        tk.Label(left_panel, text="AI MODULES", 
                font=('Arial', 14, 'bold'),
                bg='#2d2d2d', fg='white').pack(pady=10)
        
        # Scrollable button frame
        canvas = tk.Canvas(left_panel, bg='#2d2d2d', highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_panel, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2d2d2d')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Enable mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Create module buttons
        for i, (name, info) in enumerate(self.modules.items(), 1):
            btn_frame = tk.Frame(scrollable_frame, bg='#2d2d2d')
            btn_frame.pack(pady=5, padx=10, fill='x')
            
            btn = tk.Button(btn_frame, 
                          text=f"{i}. {name}",
                          command=info['function'],
                          bg='#404040',
                          fg='white',
                          font=('Arial', 11, 'bold'),
                          relief='raised',
                          bd=2,
                          cursor='hand2',
                          width=25,
                          height=2)
            btn.pack()
            
            desc = tk.Label(btn_frame, 
                          text=info['description'],
                          bg='#2d2d2d',
                          fg='#888888',
                          font=('Arial', 14),
                          wraplength=250)
            desc.pack()
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Right panel - Output area
        right_panel = tk.Frame(main_container, bg='#2d2d2d')
        right_panel.pack(side='right', fill='both', expand=True)
        
        tk.Label(right_panel, text="MODULE OUTPUT", 
                font=('Arial', 14, 'bold'),
                bg='#2d2d2d', fg='white').pack(pady=10)
        
        # Output text area
        self.output = scrolledtext.ScrolledText(
            right_panel,
            bg='#1e1e1e',
            fg='#00ff00',
            font=('Consolas', 18),
            wrap='word',
            insertbackground='white'
        )
        self.output.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Input area
        input_frame = tk.Frame(right_panel, bg='#2d2d2d')
        input_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(input_frame, text="Input:", 
                bg='#2d2d2d', fg='white',
                font=('Arial', 10)).pack(side='left', padx=5)
        
        self.input_field = tk.Entry(input_frame, 
                                    bg='#1e1e1e',
                                    fg='white',
                                    font=('Consolas', 10),
                                    insertbackground='white')
        self.input_field.pack(side='left', fill='x', expand=True, padx=5)
        self.input_field.bind('<Return>', lambda e: self.send_input())
        
        send_btn = tk.Button(input_frame,
                           text="Send",
                           command=self.send_input,
                           bg='#404040',
                           fg='white',
                           cursor='hand2')
        send_btn.pack(side='left', padx=5)
        
        clear_btn = tk.Button(input_frame,
                            text="Clear Output",
                            command=self.clear_output,
                            bg='#404040',
                            fg='white',
                            cursor='hand2')
        clear_btn.pack(side='left', padx=5)
        
        # Welcome message
        self.print_output("=" * 60)
        self.print_output("WELCOME TO AUTOMOTIVE AI SUITE")
        self.print_output("Select a module from the left panel to begin")
        self.print_output("=" * 60 + "\n")
        
    def print_output(self, text):
        # Print text to output area
        self.output.insert('end', str(text) + '\n')
        self.output.see('end')
        self.root.update()

    def print_output_wrapper(self, text):
        # Acts like print(), but routes text into GUI safely.
        # Schedule GUI update on the main thread to avoid Tkinter threading issues
        # Use schedule_gui to avoid Tk thread issues
        self.schedule_gui(self.print_output, text)
        
    def clear_output(self):
        # Clear the output area
        self.output.delete('1.0', 'end')
        
    def send_input(self):
        # Handle input sending
        user_input = self.input_field.get()
        if user_input.strip():
            # If a module is active and expects input, send through queue instead
            if self.module_input_queue is not None:
                try:
                    self.module_input_queue.put(user_input)
                    # also show the input in the GUI
                    self.print_output(f"\n>>> {user_input}")
                except Exception as e:
                    self.print_output(f"Failed to send to module: {e}")
            else:
                self.print_output(f"\n>>> {user_input}")
            self.input_field.delete(0, 'end')
            # Input is now available for modules to use
            
    def run_module_template(self, module_name, script_path):
        # Template for running modules - captures print output
        self.clear_output()
        self.print_output(f"{'=' * 60}")
        self.print_output(f"LAUNCHING: {module_name}")
        self.print_output(f"{'=' * 60}\n")
        
        try:
            # Run as subprocess (safer for complex scripts with graphics)
            import subprocess
            result = subprocess.run(['python', f'modules/{script_path}'],
                                  capture_output=True, text=True, timeout=30)
            output = result.stdout
            self.print_output(output if output else "Module executed successfully!")
            
        except FileNotFoundError:
            self.print_output(f"ERROR: Could not find modules/{script_path}")
            self.print_output("Make sure your script is in the modules/ folder")
        except Exception as e:
            self.print_output(f"ERROR: {str(e)}")
            self.print_output("\nIf this module uses matplotlib/turtle, it should open in a separate window.")
    
    def run_chatbotAuto_rev2(self):
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Autobot - Automotive Troubleshooting Chatbot")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.chatbotAuto_rev2 as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside chatbot prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                bot = chatmod.autobot()
                bot.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()

    def run_CorneringBot(self):
        # Launch CorneringBot
        self.print_output("Launching CorneringBot...")
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Autobot - Automotive Troubleshooting Chatbot")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.chat2 as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside chatbot prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                bot = chatmod.CorneringBot()
                bot.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()
    
    def run_cruiseControl(self):
        # Launch Cruise Control Simulation
        self.clear_output()
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Cruise Control Simulation")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.simpler as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside chatbot prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                chatmod.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()
    
    def run_CarRecommender(self):
        self.print_output("Launching Car Recommender...")
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Car Recommender Module")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.vehicleSearch as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside chatbot prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                chatmod.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()
    
    def run_mpgRegressor(self):
        # Launch KNN Regressor
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("KNN Regressor - MPG Prediction")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.kNNreg as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside module prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                chatmod.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()
    
    def run_Local_files_scraper(self):
        # Launch Analyst
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Document Analyst - Sentiment Analysis")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.analyst as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside module prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                chatmod.main_menu()

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()
    
    def run_carSnake(self):
        self.run_module_template("carSnake", "carSnake.py")
        
    def run_raceCar(self):
        self.run_module_template("raceCar", "raceCar.py")
        
    def run_cheese2(self):
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("Chess Game - Automotive AI Strategy")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.cheese2 as chessmod
                
                # Monkey-patch module-level print function so print() inside module prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chessmod.print = _module_print

                # Call the game function with AI vs AI and display enabled
                chessmod.play_chess_game(player1_type="ai", player2_type="ai", display_board=True)
                
            except ImportError as e:
                self.print_output_wrapper(f"ERROR: Could not import chess module: {str(e)}")
            except Exception as e:
                self.print_output_wrapper(f"ERROR: {str(e)}")
                import traceback
                self.print_output_wrapper(traceback.format_exc())
        
        # Run in background thread to avoid blocking GUI
        thread = threading.Thread(target=thread_target, daemon=True)
        thread.start()
        
    def run_stochasticGame(self):
        # Launch AI car training game
        def thread_target():
            # Schedule clear on main thread to avoid cross-thread Tk errors
            self.schedule_gui(self.clear_output)
            self.print_output_wrapper("=" * 60)
            self.print_output_wrapper("AI Car Training Game - Stochastic Simulation")
            self.print_output_wrapper("=" * 60 + "\n")

            try:
                import importlib
                import modules.stochasticGame1 as chatmod
                # Create a queue for input buffering
                q = queue.Queue()
                self.module_input_queue = q

                # Monkey-patch module-level print function so print() inside module prints to GUI
                def _module_print(*args, sep=' ', end='\n', file=None, flush=False):
                    text = sep.join(map(str, args))
                    self.print_output_wrapper(text)

                chatmod.print = _module_print

                # Monkey-patch module input() to read from GUI queue
                def _module_input(prompt=""):
                    if prompt:
                        # Show the prompt in GUI and ensure it's visible
                        self.print_output_wrapper(prompt)
                    # Block until GUI provides an input via the queue
                    try:
                        value = q.get()
                        return value
                    except Exception as e:
                        self.print_output(f"Input queue error: {e}")
                        return ""

                chatmod.input = _module_input

                game = chatmod.AutonomousVehicleAIGame()
                game.display_intro()
                basic_result = game.basic_level()
                advanced_result = game.advanced_level()
                game.display_final_report(basic_result, advanced_result)

            except Exception as e:
                self.print_output_wrapper(f"Error: {e}")
            finally:
                # Clean up queue when module finishes
                self.module_input_queue = None

        threading.Thread(target=thread_target, daemon=True).start()


def main():
    root = tk.Tk()
    app = AutoAISuite(root)
    root.mainloop()


if __name__ == "__main__":
    main()