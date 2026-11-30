
"""Interactive Turing Machine Simulator with improved visualization."""

from pathlib import Path
import threading

from TMsim.machine import TuringMachine
from TMsim.execution import ExecutionEngine
from TMsim.visualization import TerminalVisualizer


ROOT = Path(__file__).resolve().parent


def main():

    # Select machine definition
    default_file = ROOT / "codes" / "1tape_inverse.txt"

    print("\n" + "=" * 60)
    print("             TURING MACHINE SIMULATOR")
    print("=" * 60)

    print(f"Default machine: {default_file.name}")

    choice = input(
        "\nMachine file [press Enter for default]: "
    ).strip()

    machine_file = Path(choice).expanduser() if choice else default_file

    if not machine_file.is_absolute():
        machine_file = ROOT / machine_file

    if not machine_file.exists():
        raise SystemExit(f"Machine definition not found: {machine_file}")

    # Get input
    input_string = input("Enter input string: ").strip()

    # Initialize machine
    machine = TuringMachine.from_txt(str(machine_file))
    machine.load_input(input_string)

    # Initialize execution engine
    engine = ExecutionEngine(
        machine,
        input_string=input_string,
        max_steps=10000,
        delay=0.15
    )

    # Initialize visualization
    visualizer = TerminalVisualizer(engine)

    # Display initial configuration
    visualizer.display_all()

    print("\nAVAILABLE COMMANDS")
    print("-" * 60)
    print("step    : Execute one transition")
    print("run     : Execute continuously")
    print("pause   : Pause execution")
    print("resume  : Resume execution")
    print("status  : Display current machine status")
    print("history : Display previous transitions")
    print("reset   : Restart the simulation")
    print("quit    : Exit the simulator")
    print("-" * 60)

    worker = None

    while True:

        command = input("\nTM> ").strip().lower()

        # Execute one step
        if command == "step":

            engine.execute_step()
            visualizer.display_all()

        # Run continuously
        elif command == "run":

            if worker and worker.is_alive():
                print("Execution is already running.")

            else:
                worker = threading.Thread(
                    target=engine.run_continuously,
                    daemon=True
                )

                worker.start()

                print("Continuous execution started.")
                print("Use 'pause' to pause execution.")
                print("Use 'status' to view the latest configuration.")

        # Pause
        elif command == "pause":

            engine.pause()
            visualizer.display_all()

        # Resume
        elif command == "resume":

            engine.resume()
            print("Execution resumed.")

        # Display status
        elif command == "status":

            visualizer.display_all()

        # Display execution history
        elif command == "history":

            history = engine.get_history()

            print("\nEXECUTION HISTORY")
            print("-" * 60)

            if history:

                for item in history:

                    before = item["before"]
                    after = item["after"]

                    print(
                        f"Step {before['step']} : "
                        f"{before['state']} ---> {after['state']}"
                    )

            else:
                print("No transitions recorded yet.")

        # Reset machine
        elif command == "reset":

            if worker and worker.is_alive():
                engine.stop()
                worker.join(timeout=2)
                worker = None

            engine.reset()

            print("\nSimulation reset successfully.")

            visualizer.display_all()

        # Exit
        elif command in {"quit", "exit"}:

            engine.stop()

            if worker and worker.is_alive():
                worker.join(timeout=2)

            print("\nTuring Machine Simulator closed.")
            break

        elif command:

            print(
                "Invalid command. Available commands: "
                "step, run, pause, resume, status, history, reset, quit"
            )


if __name__ == "__main__":
    main()
