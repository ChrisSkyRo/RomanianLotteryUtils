from system_io import load_system

def fill_system(system, number_pool):
    """
    Fill in the system by replacing numbers 1-12 with actual values from the pool.
    The first number in the pool replaces 1, second replaces 2, etc.
    """
    if not system or not number_pool:
        return system
    
    # Create mapping: 1 -> first pool number, 2 -> second pool number, etc.
    mapping = {i+1: number_pool[i] for i in range(min(len(number_pool), 12))}
    
    # Fill in the system using the mapping
    filled_system = []
    for line in system:
        filled_line = [mapping.get(num, num) for num in line]  # Keep original if no mapping
        filled_system.append(filled_line)
    
    return filled_system

def get_number_pool():
    """Get 12 numbers from user input on a single line separated by spaces."""
    while True:
        try:
            user_input = input("Enter 12 numbers separated by spaces: ").strip()
            numbers = [int(x) for x in user_input.split()]
            
            if len(numbers) != 12:
                print(f"Error: Expected 12 numbers, but got {len(numbers)}. Please try again.")
                continue
            
            return numbers
        except ValueError:
            print("Error: Please enter only valid integers separated by spaces.")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
            return None

def main():
    # Read the system from file
    try:
        system = load_system('test_system.txt')
    except (OSError, ValueError) as e:
        print(f"Could not load test_system.txt: {e}")
        return
    
    print("Original system:")
    for line in system:
        print(line)
    
    print("\n" + "="*50 + "\n")
    
    # Get number pool from user
    number_pool = get_number_pool()
    
    if number_pool is None:
        return
    
    print("\n" + "="*50 + "\n")
    print("Number pool:", number_pool)
    
    # Fill in the system
    filled_system = fill_system(system, number_pool)
    
    print("\nFilled system:")
    for line in filled_system:
        print(line)
    
    # Optionally save to file
    save_option = input("\nSave filled system to file? (y/n): ").lower()
    if save_option == 'y':
        filename = input("Enter filename (default: filled_system.txt): ").strip()
        if not filename:
            filename = 'filled_system.txt'
        
        with open(filename, 'w') as file:
            file.write("[\n")
            for i, line in enumerate(filled_system):
                if i < len(filled_system) - 1:
                    file.write(f"    {line},\n")
                else:
                    file.write(f"    {line}\n")
            file.write("]\n")
        print(f"Filled system saved to '{filename}'")

if __name__ == "__main__":
    main()
    