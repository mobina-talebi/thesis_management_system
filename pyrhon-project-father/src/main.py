import os
from cli import CLI
from database import DatabaseManager

def main():

    db_manager = DatabaseManager(data_dir='data')
    # Initialize CLI with database
    cli = CLI(db_manager)
    # Create directories if they don't exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('files/theses_files', exist_ok=True)
    # Run main menu loop
    cli.run()

if __name__ == "__main__":
    main()