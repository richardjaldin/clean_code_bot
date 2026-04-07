class Item:
    """Represents an item in the inventory."""

    def __init__(self, name, quantity):
        """Initializes an item with a name and quantity."""
        self.name = name
        self.quantity = quantity

class Inventory:
    """Manages a collection of items."""

    def __init__(self):
        """Initializes an empty inventory."""
        self.items = []

    def add_item(self, item):
        """Adds an item to the inventory."""
        self.items.append(item)

    def remove_item(self, item_name):
        """Removes an item from the inventory."""
        self.items = [item for item in self.items if item.name != item_name]

    def list_items(self):
        """Lists all items in the inventory."""
        for item in self.items:
            print(f"{item.name}: {item.quantity}")

def get_user_input(prompt):
    """Gets user input and validates it."""
    while True:
        user_input = input(prompt)
        try:
            return int(user_input)
        except ValueError:
            print("Invalid input. Please enter a number.")

def main():
    """Runs the inventory management system."""
    inventory = Inventory()

    while True:
        print("1. Add item")
        print("2. Remove item")
        print("3. List items")
        print("4. Quit")

        choice = get_user_input("Enter your choice: ")

        if choice == 1:
            name = input("Enter item name: ")
            quantity = get_user_input("Enter item quantity: ")
            inventory.add_item(Item(name, quantity))
        elif choice == 2:
            name = input("Enter item name to remove: ")
            inventory.remove_item(name)
        elif choice == 3:
            inventory.list_items()
        elif choice == 4:
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
