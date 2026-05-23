import json
from typing import List, Dict, Optional

class UserArrayManager:
    """
    A class that demonstrates how to manage in-memory data using Python's dynamic array (List).
    It provides robust CRUD (Create, Read, Update, Delete) operations, along with filtering and sorting capabilities.
    """
    
    def __init__(self):
        # Python uses dynamic arrays called "lists" which can grow and shrink automatically.
        self.users: List[Dict] = []
        self._next_id = 1
        
    def add_user(self, name: str, email: str, role: str) -> Dict:
        """CREATE: Adds a new user dictionary to the array."""
        user = {
            "id": self._next_id,
            "name": name,
            "email": email,
            "role": role,
            "active": True
        }
        self.users.append(user)
        self._next_id += 1
        return user
        
    def get_all_users(self) -> List[Dict]:
        """READ: Returns the entire array of users."""
        return self.users
        
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """READ: Searches the array for a specific user by ID."""
        for user in self.users:
            if user["id"] == user_id:
                return user
        return None
        
    def update_user(self, user_id: int, updates: Dict) -> Optional[Dict]:
        """UPDATE: Modifies an existing user in the array."""
        user = self.get_user_by_id(user_id)
        if user:
            # Update only the allowed keys
            for key in ["name", "email", "role", "active"]:
                if key in updates:
                    user[key] = updates[key]
            return user
        return None
        
    def delete_user(self, user_id: int) -> bool:
        """DELETE: Removes a user from the array based on ID."""
        for i, user in enumerate(self.users):
            if user["id"] == user_id:
                # the .pop() method removes the item at the specified index
                self.users.pop(i)
                return True
        return False
        
    def filter_by_role(self, role: str) -> List[Dict]:
        """FILTER: Returns a new array containing only users that match the role."""
        # Using list comprehension for efficient filtering
        return [user for user in self.users if user["role"].lower() == role.lower()]
        
    def sort_by_name(self, reverse: bool = False) -> List[Dict]:
        """SORT: Returns a new array sorted by the user's name."""
        # The sorted() function returns a new list
        return sorted(self.users, key=lambda u: u["name"], reverse=reverse)
        
    def get_total_count(self) -> int:
        """Returns the current size of the array."""
        return len(self.users)

# ==========================================
# Practical Example Usage
# ==========================================
if __name__ == "__main__":
    print("--- Initializing UserArrayManager ---")
    manager = UserArrayManager()
    
    # 1. CREATE
    print("\n[+] Adding Users...")
    manager.add_user("Alice Smith", "alice@edu.com", "Admin")
    manager.add_user("Bob Johnson", "bob@edu.com", "Teacher")
    manager.add_user("Charlie Brown", "charlie@edu.com", "Student")
    manager.add_user("Diana Prince", "diana@edu.com", "Teacher")
    
    # 2. READ
    print(f"\n[i] Total users in array: {manager.get_total_count()}")
    print("All Users:", json.dumps(manager.get_all_users(), indent=2))
    
    # 3. FILTER
    print("\n[i] Filtering array for 'Teacher' role:")
    teachers = manager.filter_by_role("Teacher")
    for t in teachers:
        print(f"  - {t['name']} ({t['email']})")
        
    # 4. SORT
    print("\n[i] Sorting array by name alphabetically:")
    sorted_users = manager.sort_by_name()
    for u in sorted_users:
        print(f"  - {u['name']}")
        
    # 5. UPDATE
    print("\n[*] Updating Bob's role to 'Admin'...")
    manager.update_user(2, {"role": "Admin", "active": False})
    print("Bob updated:", manager.get_user_by_id(2))
    
    # 6. DELETE
    print("\n[-] Deleting Charlie from the array...")
    manager.delete_user(3)
    print(f"Total users left: {manager.get_total_count()}")
