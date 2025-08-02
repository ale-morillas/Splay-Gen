# Splay-Gen: Spotify Playlist Generator

#### Video Demo: <https://youtu.be/RytHgcvDzHo>
#### Description:

Splay-Gen is an intelligent CLI application that creates personalized Spotify playlists using AI-powered genre/mood analysis. Combining Spotify's API with OpenAI's GPT-4, it bridges music metadata analysis with contextual understanding to generate playlists that adapt to both musical preferences and emotional states.

## File Structure & Key Components

### `openai_api.py`
- **Core Function**: Generates song recommendations using GPT-4
- **Features**:
  - Crafts precise prompts combining genre/mood parameters
  - Parses AI responses into valid Python lists
  - Implements regex sanitization for API safety
- **Design Choice**: Used GPT-4 over smaller models for better understanding of nuanced genre/mood combinations

### `auth_code.py`
- **Core Function**: Handles Spotify OAuth2 authentication
- **Features**:
  - Local webserver for auth callback handling
  - Automatic browser redirection
  - Token management with refresh capabilities
- **Design Choice**: Implemented full OAuth flow instead of implicit grant for better security

### `spotify_utils.py`
- **Core Function**: Spotify API operations
- **Features**:
  - Playlist creation with custom metadata
  - Track searching using acoustic fingerprinting
  - Batch song insertion
- **Design Choice**: Used track URI instead of ID for future podcast/episode support

### `project.py`
- **Core Function**: Main application logic
- **Features**:
  - Interactive CLI menu system
  - Input validation for genres/moods
  - CSV export functionality
  - Animated loading sequences
- **Design Choice**: Opted for CLI over web app for lower resource usage

### `genres.json` & `genres.csv`
- **Core Function**: Genre database (1,382 entries)
- **Features**:
  - Covers niche subgenres from "Blackgaze" to "Zouglou"
  - Dual format support for different use cases
- **Design Choice**: Maintained JSON for programmatic access and CSV for user readability

### `test_project.py`
- **Core Function**: Comprehensive test suite
- **Features**:
  - Mocked API responses
  - Input simulation
  - Coverage for 90%+ of codebase
- **Design Choice**: Prioritized integration tests over unit tests for workflow accuracy

## Key Design Decisions

### 1. Hybrid Recommendation System
Combined Spotify's acoustic analysis with GPT-4's contextual understanding to balance technical metadata with human music perception. Debated using pure ML models vs API-based solutions, chose GPT-4 for its zero-shot learning capabilities with obscure genres.

### 2. Genre Database Structure
Curated 1,382 genres from multiple sources, opting for breadth over depth to support niche musical tastes. Implemented fuzzy matching before settling on exact matches to prevent misclassifications.

### 3. Authentication Flow
Chose temporary local server over token caching to prioritize security. Implemented automatic browser closure post-auth for cleaner UX.

### 4. Error Handling Architecture
Designed resilient system with:
- API rate limit tracking
- GPT output validation
- Network failure recovery
- Input sanitization layers