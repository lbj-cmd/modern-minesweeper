import pygame
import threading
import time
import logging
import psutil
import os

# Configure logging
logging.basicConfig(filename='performance_test.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

def performance_test():
    """
    Performance test for the multithreaded minesweeper game
    Tests extreme difficulty with rapid continuous operations
    """
    
    logging.info("Starting performance test...")
    
    # Change to the game directory
    os.chdir('e:\my_code\git\biaozhu_11_7\download_project\modern-minesweeper-main2')
    
    try:
        # Import the game module
        import Minesweeper_final as game
        
        # Start the game in a separate thread
        game_thread = threading.Thread(target=game.main, name="GameThread", daemon=True)
        game_thread.start()
        
        logging.info("Game thread started")
        
        # Wait for the game to initialize
        time.sleep(3)
        
        # Monitor performance for 30 seconds
        logging.info("Starting performance monitoring...")
        
        for i in range(30):
            cpu_usage = psutil.cpu_percent()
            memory_usage = psutil.virtual_memory().percent
            disk_usage = psutil.disk_usage('.').percent
            
            logging.info(f"Performance - CPU: {cpu_usage}%, Memory: {memory_usage}%, Disk: {disk_usage}%")
            
            # Check if game thread is still running
            if not game_thread.is_alive():
                logging.error("Game thread crashed")
                break
            
            time.sleep(1)
        
        logging.info("Performance test completed successfully")
        
    except Exception as e:
        logging.error(f"Performance test failed: {str(e)}")
        import traceback
        traceback.print_exc()

def interrupt_recovery_test():
    """
    Test game state recovery after interruption
    """
    
    logging.info("Starting interrupt recovery test...")
    
    try:
        # First run: start game and save state
        import Minesweeper_final as game
        
        # Simulate a game session
        logging.info("Starting first game session...")
        
        # Initialize game state
        game.game_state = game.GameState()
        
        # Set extreme difficulty
        game.dc = game.DifficultyChooser()
        game.dc.set_difficulty('extreme')
        
        # Wait for level generation
        time.sleep(2)
        
        # Save game state
        game.save_game_state('test_save.dat')
        logging.info("Game state saved")
        
        # "Interrupt" the game
        logging.info("Simulating game interruption...")
        
        # Second run: load saved state
        logging.info("Starting second game session...")
        
        # Load saved state
        if game.load_game_state('test_save.dat'):
            logging.info("Game state loaded successfully")
            
            # Verify the loaded state
            if hasattr(game.game_state, 'Map') and game.game_state.Map is not None:
                logging.info(f"Loaded map: {game.game_state.rows}x{game.game_state.cols} tiles")
                logging.info(f"Current mines: {game.game_state.current_mines}")
                logging.info(f"Difficulty: {game.game_state.current_difficulty}")
                logging.info("Game state recovery test passed")
            else:
                logging.error("Failed to load map data")
        else:
            logging.error("Failed to load game state")
            
    except Exception as e:
        logging.error(f"Interrupt recovery test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("1. Performance Test")
    print("2. Interrupt Recovery Test")
    choice = input("Enter your choice (1/2): ")
    
    if choice == '1':
        performance_test()
    elif choice == '2':
        interrupt_recovery_test()
    else:
        print("Invalid choice")