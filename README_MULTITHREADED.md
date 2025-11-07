# Modern Minesweeper - Multithreaded Version

This document describes the multithreaded version of the Modern Minesweeper game, which has been refactored to address performance bottlenecks and improve overall game experience.

## Architecture Overview

The game has been refactored into a multi-threaded architecture with the following main components:

### 1. Main Thread
- **Responsibilities**: Handles Pygame rendering and user input events
- **Key Features**: 
  - Event handling (mouse clicks, keyboard inputs)
  - Screen rendering with screen shake effects
  - UI updates and animations
  - Thread communication coordination

### 2. Logic Thread
- **Responsibilities**: Performs all game logic calculations
- **Key Features**: 
  - Level generation and mine placement
  - Tile revealing logic (including flood fill for empty tiles)
  - Flagging functionality
  - Chording mechanics
  - Win/lose condition checking
  - Particle system updates
  - Screen shake timer management

### 3. Resource Thread
- **Responsibilities**: Manages dynamic resource loading and unloading
- **Key Features**: 
  - Asynchronous resource loading
  - Memory optimization through resource management
  - Background asset processing

### 4. Performance Monitoring Thread
- **Responsibilities**: Tracks system performance metrics
- **Key Features**: 
  - Real-time CPU usage monitoring
  - Memory usage tracking
  - Memory leak detection (via garbage collection monitoring)
  - Performance logging for analysis

## Thread Communication

All threads communicate through thread-safe queues:

- `logic_request_queue`: Main thread sends requests to logic thread
- `logic_response_queue`: Logic thread sends responses back to main thread
- `resource_queue`: Resource loading requests
- `performance_queue`: Performance data and error logs

## Key Improvements

### 1. Thread Safety
- All shared data is accessed through synchronized queues
- No direct memory sharing between threads
- Game state is managed centrally but accessed through controlled interfaces

### 2. Dynamic Resource Management
- Resources are loaded on demand
- Unused resources are automatically unloaded
- Memory usage is optimized for large game boards

### 3. Performance Monitoring
- Real-time performance metrics are logged
- CPU and memory usage are tracked
- Memory leaks are detected through garbage collection
- Performance data is written to `minesweeper.log` for analysis

### 4. Game State Snapshot
- Full game state can be saved to disk
- Automatic state saving on game exit
- Support for seamless game recovery
- State files are saved as `game_state.dat`

### 5. Particle System Optimization
- Particle updates are handled in the logic thread
- Efficient particle pooling mechanism
- Support for large numbers of particles without performance degradation

## Testing

### Performance Test
The `performance_test.py` script can be used to test the game's performance:

```bash
python performance_test.py
```

This will:
1. Start the game in extreme difficulty mode
2. Monitor CPU, memory, and disk usage for 30 seconds
3. Log performance data to `performance_test.log`

### Interrupt Recovery Test
The same script can test game state recovery:

```bash
python performance_test.py
```

This will:
1. Start a game session
2. Save the game state
3. "Interrupt" the game
4. Restart and load the saved state
5. Verify the state recovery

## Usage

### Running the Game
```bash
python Minesweeper_final.py
```

### Loading a Saved Game
The game will automatically attempt to load a saved game state on startup. If no saved state exists, it will start a new game.

### Manual State Management
- Press `ESC` to quit and save the current game state
- The game will automatically save state when closed normally

## Logs

All events and performance data are logged to:
- `minesweeper.log`: Game events and thread operations
- `performance_test.log`: Performance test results

## Performance Optimization Tips

1. **Extreme Difficulty**: The game now handles large boards (40x40) with 250 mines efficiently
2. **Particle Effects**: Even with hundreds of particles, the game maintains smooth performance
3. **Input Handling**: User inputs are processed immediately without delay
4. **Memory Usage**: Memory is efficiently managed through dynamic resource loading

## Technical Details

- **Language**: Python 3
- **Framework**: Pygame
- **Threading**: Python threading module with queue-based communication
- **Performance Monitoring**: psutil library
- **Serialization**: Pickle for game state saving

## Comparison with Original Version

| Feature | Original | Multithreaded |
|---------|----------|---------------|
| Rendering | Single-threaded | Separated from logic |
| Logic | Single-threaded | Dedicated thread |
| Input | Blocking | Non-blocking |
| Performance | May lag on large boards | Smooth even on extreme difficulty |
| Memory Usage | Static | Dynamic with unloading |
| State Saving | None | Full snapshot support |
| Performance Monitoring | None | Real-time tracking |