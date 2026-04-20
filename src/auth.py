"""
Module d'authentification pour le système de gestion des notes Moodle
"""

class AuthManager:
    """Gestionnaire d'authentification avec base de données simulée"""
    
    def __init__(self):
        """Initialise le gestionnaire avec les utilisateurs de test"""
        # Base de données simulée des utilisateurs
        # IMPORTANT: Les noms des étudiants doivent correspondre EXACTEMENT aux noms dans votre fichier CSV
        self.users = {
            # ========== ADMINISTRATEUR ==========
            "admin": {
                "password": "admin123",
                "role": "Administrateur",
                "nom": "Administrateur Système",
                "username": "admin",
                "email": "admin@school.com"
            },
            
            # ========== ENSEIGNANTS ==========
            "prof1": {
                "password": "prof123",
                "role": "Enseignant",
                "nom": "Prof. Jean Martin",
                "username": "prof1",
                "email": "j.martin@school.com",
                "matiere": "Mathématiques"
            },
            "enseignant": {
                "password": "prof123",
                "role": "Enseignant",
                "nom": "Prof. Marie Dubois",
                "username": "enseignant",
                "email": "m.dubois@school.com",
                "matiere": "Physique"
            },
            "prof": {
                "password": "prof123",
                "role": "Enseignant",
                "nom": "Prof. Pierre Durand",
                "username": "prof",
                "email": "p.durand@school.com",
                "matiere": "Informatique"
            },
            
            # ========== ÉTUDIANTS ==========
            # ATTENTION: Le champ "nom" doit correspondre EXACTEMENT au nom dans votre fichier CSV
            "etudiant1": {
                "password": "etud123",
                "role": "Étudiant",
                "nom": "Jean Dupont",  # Doit exister dans le CSV
                "username": "etudiant1",
                "email": "jean.dupont@student.com",
                "classe": "L3 Informatique"
            },
            "etudiant2": {
                "password": "etud123",
                "role": "Étudiant",
                "nom": "Marie Martin",  # Doit exister dans le CSV
                "username": "etudiant2",
                "email": "marie.martin@student.com",
                "classe": "L3 Informatique"
            },
            "etudiant": {
                "password": "etud123",
                "role": "Étudiant",
                "nom": "Pierre Durand",  # Doit exister dans le CSV
                "username": "etudiant",
                "email": "pierre.durand@student.com",
                "classe": "L3 Informatique"
            },
            "etudiant3": {
                "password": "etud123",
                "role": "Étudiant",
                "nom": "Sophie Bernard",
                "username": "etudiant3",
                "email": "sophie.bernard@student.com",
                "classe": "L3 Informatique"
            },
            "etudiant4": {
                "password": "etud123",
                "role": "Étudiant",
                "nom": "Luc Petit",
                "username": "etudiant4",
                "email": "luc.petit@student.com",
                "classe": "L3 Informatique"
            }
        }
    
    def authenticate(self, username, password):
        """
        Authentifie un utilisateur avec son nom d'utilisateur et mot de passe
        
        Args:
            username (str): Nom d'utilisateur
            password (str): Mot de passe
            
        Returns:
            dict: Informations de l'utilisateur si authentification réussie, None sinon
        """
        # Normaliser le nom d'utilisateur (enlever espaces, mettre en minuscule)
        username = username.strip().lower()
        
        # Vérifier si l'utilisateur existe
        if username in self.users:
            user = self.users[username]
            
            # Vérifier le mot de passe
            if user["password"] == password:
                # Retourner une copie des informations utilisateur (sans le mot de passe)
                user_info = user.copy()
                return user_info
        
        # Authentification échouée
        return None
    
    def get_user_info(self, username):
        """
        Récupère les informations d'un utilisateur par son nom d'utilisateur
        
        Args:
            username (str): Nom d'utilisateur
            
        Returns:
            dict: Informations de l'utilisateur ou None si non trouvé
        """
        username = username.strip().lower()
        
        if username in self.users:
            user_info = self.users[username].copy()
            # Ne pas retourner le mot de passe
            if 'password' in user_info:
                del user_info['password']
            return user_info
        
        return None
    
    def get_user_by_name(self, nom):
        """
        Récupère un utilisateur par son nom complet
        
        Args:
            nom (str): Nom complet de l'utilisateur
            
        Returns:
            dict: Informations de l'utilisateur ou None si non trouvé
        """
        for username, user in self.users.items():
            if user['nom'].lower() == nom.lower():
                user_info = user.copy()
                if 'password' in user_info:
                    del user_info['password']
                return user_info
        
        return None
    
    def add_user(self, username, password, role, nom, **kwargs):
        """
        Ajoute un nouvel utilisateur au système
        
        Args:
            username (str): Nom d'utilisateur unique
            password (str): Mot de passe
            role (str): Rôle (Administrateur, Enseignant, Étudiant)
            nom (str): Nom complet
            **kwargs: Autres informations (email, classe, matiere, etc.)
            
        Returns:
            bool: True si l'utilisateur a été ajouté, False si le username existe déjà
        """
        username = username.strip().lower()
        
        if username in self.users:
            return False
        
        self.users[username] = {
            "password": password,
            "role": role,
            "nom": nom,
            "username": username,
            **kwargs
        }
        
        return True
    
    def update_password(self, username, new_password):
        """
        Met à jour le mot de passe d'un utilisateur
        
        Args:
            username (str): Nom d'utilisateur
            new_password (str): Nouveau mot de passe
            
        Returns:
            bool: True si mis à jour, False sinon
        """
        username = username.strip().lower()
        
        if username in self.users:
            self.users[username]["password"] = new_password
            return True
        
        return False
    
    def delete_user(self, username):
        """
        Supprime un utilisateur du système
        
        Args:
            username (str): Nom d'utilisateur à supprimer
            
        Returns:
            bool: True si supprimé, False sinon
        """
        username = username.strip().lower()
        
        if username in self.users:
            del self.users[username]
            return True
        
        return False
    
    def list_users_by_role(self, role):
        """
        Liste tous les utilisateurs ayant un rôle spécifique
        
        Args:
            role (str): Rôle à filtrer (Administrateur, Enseignant, Étudiant)
            
        Returns:
            list: Liste des utilisateurs avec leurs informations (sans mot de passe)
        """
        users = []
        for username, user in self.users.items():
            if user["role"] == role:
                user_info = user.copy()
                if 'password' in user_info:
                    del user_info['password']
                users.append(user_info)
        
        return users
    
    def get_all_students_names(self):
        """
        Récupère la liste de tous les noms des étudiants
        
        Returns:
            list: Liste des noms complets des étudiants
        """
        students = self.list_users_by_role("Étudiant")
        return [student['nom'] for student in students]
    
    def verify_role(self, username, expected_role):
        """
        Vérifie si un utilisateur a le rôle attendu
        
        Args:
            username (str): Nom d'utilisateur
            expected_role (str): Rôle attendu
            
        Returns:
            bool: True si le rôle correspond, False sinon
        """
        username = username.strip().lower()
        
        if username in self.users:
            return self.users[username]["role"] == expected_role
        
        return False
    
    def count_users_by_role(self):
        """
        Compte le nombre d'utilisateurs par rôle
        
        Returns:
            dict: Dictionnaire avec le nombre d'utilisateurs par rôle
        """
        counts = {
            "Administrateur": 0,
            "Enseignant": 0,
            "Étudiant": 0
        }
        
        for user in self.users.values():
            role = user.get("role")
            if role in counts:
                counts[role] += 1
        
        return counts
    
    def search_students(self, query):
        """
        Recherche des étudiants par nom (recherche partielle)
        
        Args:
            query (str): Requête de recherche
            
        Returns:
            list: Liste des étudiants correspondants
        """
        query = query.lower().strip()
        students = self.list_users_by_role("Étudiant")
        
        results = []
        for student in students:
            if query in student['nom'].lower() or query in student['username'].lower():
                results.append(student)
        
        return results
    
    def __repr__(self):
        """Représentation textuelle du gestionnaire"""
        counts = self.count_users_by_role()
        return f"AuthManager(Admins: {counts['Administrateur']}, Enseignants: {counts['Enseignant']}, Étudiants: {counts['Étudiant']})"


# Pour tester le module
if __name__ == "__main__":
    print("=== Test du module d'authentification ===\n")
    
    auth = AuthManager()
    print(auth)
    print()
    
    # Test d'authentification réussie
    print("Test 1: Authentification admin")
    user = auth.authenticate("admin", "admin123")
    if user:
        print(f"✅ Authentification réussie: {user['nom']} - {user['role']}")
    else:
        print("❌ Authentification échouée")
    print()
    
    # Test d'authentification échouée
    print("Test 2: Authentification avec mauvais mot de passe")
    user = auth.authenticate("admin", "wrongpassword")
    if user:
        print(f"✅ Authentification réussie: {user['nom']}")
    else:
        print("❌ Authentification échouée (attendu)")
    print()
    
    # Test liste des étudiants
    print("Test 3: Liste des étudiants")
    students = auth.list_users_by_role("Étudiant")
    print(f"Nombre d'étudiants: {len(students)}")
    for student in students:
        print(f"  - {student['nom']} ({student['username']})")
    print()
    
    # Test recherche
    print("Test 4: Recherche d'étudiants")
    results = auth.search_students("jean")
    print(f"Résultats pour 'jean': {len(results)}")
    for result in results:
        print(f"  - {result['nom']}")
    print()
    
    print("=== Tests terminés ===")