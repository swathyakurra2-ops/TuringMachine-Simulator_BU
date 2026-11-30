
class TerminalVisualizer:
    """Displays Turing Machine execution in a readable format."""

    def __init__(self, engine):
        self.engine = engine

    def display_header(self):
        machine = self.engine.machine

        print("\n" + "=" * 60)
        print("             TURING MACHINE SIMULATOR")
        print("=" * 60)
        print(f" STEP NUMBER   : {machine.steps}")
        print(f" CURRENT STATE : {machine.state}")
        print(f" STATUS        : {self.engine.status}")
        print("=" * 60)

    def display_tape(self):
        machine = self.engine.machine

        for index, tape in enumerate(machine.tapes):
            print(f"\nTAPE {index + 1}")
            print("-" * 60)

            cells = []
            node = tape.first

            while node is not None:
                cells.append(node)
                node = node.next

            width = 7

            # Display head position above the current cell.
            head_line = ""
            for cell in cells:
                if cell is tape.current:
                    head_line += "   ▼   "
                else:
                    head_line += "       "

            print(head_line)

            # Display tape symbols.
            border = "+" + "+".join(["-------"] * len(cells)) + "+"
            symbols = "|" + "|".join(
                f" {str(cell.symbol):^5} " for cell in cells
            ) + "|"

            print(border)
            print(symbols)
            print(border)

            print("        HEAD POSITION: " + str(tape.head))

    def display_transition(self):
        machine = self.engine.machine
        transition = machine.last_transition

        print("\nTRANSITION DETAILS")
        print("-" * 60)

        if transition is None:
            print("No transition executed yet.")
            return

        print(
            f" STATE CHANGE : "
            f"{transition['from_state']} ---> {transition['to_state']}"
        )

        for i, (read, write, move) in enumerate(
            zip(
                transition["read"],
                transition["write"],
                transition["moves"]
            ),
            start=1
        ):
            directions = {
                "L": "<--- LEFT",
                "R": "RIGHT --->",
                "S": "STAY"
            }

            print(f"\n TAPE {i}")
            print(f" READ SYMBOL  : {read}")
            print(f" WRITE SYMBOL : {write}")
            print(f" MOVEMENT     : {directions[move]}")

    def display_result(self):
        status = self.engine.status

        messages = {
            "READY": "[...] READY TO START",
            "RUNNING": "[>] MACHINE RUNNING",
            "ACCEPTED": "[✓] INPUT ACCEPTED",
            "REJECTED": "[X] INPUT REJECTED",
            "HALTED": "[!] MACHINE HALTED",
            "STEP_LIMIT": "[!] MAXIMUM STEP LIMIT REACHED",
            "NO_TRANSITION": "[!] NO TRANSITION FOUND",
            "ERROR": "[!] EXECUTION ERROR",
            "PAUSED": "[||] EXECUTION PAUSED"
        }

        print("\n" + "=" * 60)
        print(messages.get(status, status))

        if self.engine.reason:
            print("REASON:", self.engine.reason)

        print("=" * 60)

    def display_all(self):
        self.display_header()
        self.display_tape()
        self.display_transition()
        self.display_result()
