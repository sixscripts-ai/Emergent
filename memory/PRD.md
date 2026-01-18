# Dark Intel Sports - Sports Betting Dashboard

## Original Problem Statement
Build a sports betting dashboard for placing bets on NFL, NBA, MLB, NCAA Football, NCAA Mens Basketball, NHL, and Soccer (EPL/Bundesliga/MLS/UEFA) with a design similar to vivapicks.tech.

## User Requirements
1. Use The Odds API for real sports data (API key provided)
2. All features: View odds, place bets (simulated wallet), track bet history/winnings
3. No authentication needed (single user)
4. Track placed bets in separate area

## Architecture
- **Backend**: FastAPI with MongoDB, The Odds API integration
- **Frontend**: React with cyberpunk/terminal theme (Rajdhani + JetBrains Mono fonts)
- **Database**: MongoDB for wallet, bets, odds cache

## What's Been Implemented (January 18, 2026)

### Backend APIs
- `/api/sports` - Get supported sports list
- `/api/odds/{sport_key}` - Get live odds with 24-hour caching
- `/api/odds/refresh/{sport_key}` - Force refresh odds (POST)
- `/api/cache/status` - View cache status for all sports
- `/api/wallet` - Get/manage wallet balance
- `/api/bets` - CRUD operations for bets
- `/api/bets/active` - Get pending bets
- `/api/bets/history` - Get settled bets
- `/api/bets/{id}/settle` - Mark bet as won/lost
- `/api/stats` - Get betting statistics

### Frontend Features
- Sport tabs for all 10 leagues (NFL, NBA, MLB, NCAAF, NCAAB, NHL, EPL, BUND, MLS, UEFA)
- Real-time odds display from The Odds API (cached 24h)
- **Quick Bet buttons** ($5, $10, $25, $50, $100) for fast bet placement
- **Refresh Odds button** to manually update odds (conserves API calls)
- **Cache status indicator** showing when data was last fetched
- Interactive bet slip with automatic payout calculation
- Wallet system with $1000 starting balance
- Active bets tracking with settle/cancel options
- Bet history with win/loss indicators
- Performance stats panel (win rate, total won/lost)
- Responsive design with mobile bet slip

### Design
- Dark cyberpunk theme matching vivapicks.tech
- Void black (#050505) background with grid overlay
- Neon lime (#39FF14) accent color
- Terminal-style monospace fonts for data
- Sharp edges (rounded-none) on all components

## User Personas
- Sports betting enthusiasts wanting a clean, professional interface
- Users who want to track simulated bets without real money

## Core Requirements (Static)
- [x] Real odds data from The Odds API
- [x] Simulated wallet system
- [x] Bet placement and tracking
- [x] Multiple sports/leagues support
- [x] Dark terminal aesthetic

## Prioritized Backlog
### P0 (Critical) - DONE
- [x] Core betting functionality
- [x] Real odds integration
- [x] Wallet management

### P1 (High Priority) - Future
- [ ] Odds refresh with live polling
- [ ] Multiple bookmaker comparison
- [ ] Parlay/multi-bet support

### P2 (Nice to Have)
- [ ] Historical performance charts
- [ ] Favorite teams/games
- [ ] Push notifications for odds changes

## Next Tasks
1. Add parlay betting (combine multiple bets)
2. Implement odds comparison across bookmakers
3. Add live score updates
4. Historical performance charts
