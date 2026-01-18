import requests
import sys
import json
from datetime import datetime

class SportsAPITester:
    def __init__(self, base_url="https://all-league-bets.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, params=params, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            
            result = {
                "test_name": name,
                "method": method,
                "endpoint": endpoint,
                "expected_status": expected_status,
                "actual_status": response.status_code,
                "success": success,
                "response_data": None,
                "error": None
            }

            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    result["response_data"] = response.json()
                except:
                    result["response_data"] = response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    result["error"] = error_data
                    print(f"   Error: {error_data}")
                except:
                    result["error"] = response.text
                    print(f"   Error: {response.text}")

            self.test_results.append(result)
            return success, result["response_data"]

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            result = {
                "test_name": name,
                "method": method,
                "endpoint": endpoint,
                "expected_status": expected_status,
                "actual_status": "ERROR",
                "success": False,
                "response_data": None,
                "error": str(e)
            }
            self.test_results.append(result)
            return False, {}

    def test_health_endpoints(self):
        """Test basic health endpoints"""
        print("\n=== TESTING HEALTH ENDPOINTS ===")
        
        # Test root endpoint
        self.run_test("Root Endpoint", "GET", "", 200)
        
        # Test health endpoint
        self.run_test("Health Check", "GET", "health", 200)

    def test_sports_endpoints(self):
        """Test sports-related endpoints"""
        print("\n=== TESTING SPORTS ENDPOINTS ===")
        
        # Test supported sports
        success, sports_data = self.run_test("Get Supported Sports", "GET", "sports", 200)
        
        if success and sports_data:
            print(f"   Found {sports_data.get('count', 0)} supported sports")
            return sports_data.get('sports', [])
        return []

    def test_odds_endpoints(self):
        """Test odds-related endpoints"""
        print("\n=== TESTING ODDS ENDPOINTS ===")
        
        # Test NFL odds (default sport)
        success, odds_data = self.run_test("Get NFL Odds", "GET", "odds/americanfootball_nfl", 200)
        
        if success:
            print(f"   Found {len(odds_data.get('odds', []))} NFL games")
        
        # Test NBA odds
        success, nba_data = self.run_test("Get NBA Odds", "GET", "odds/basketball_nba", 200)
        
        if success:
            print(f"   Found {len(nba_data.get('odds', []))} NBA games")
        
        # Test invalid sport
        self.run_test("Invalid Sport", "GET", "odds/invalid_sport", 200)  # API might still return 200 with empty data
        
        return odds_data.get('odds', []) if success else []

    def test_wallet_endpoints(self):
        """Test wallet-related endpoints"""
        print("\n=== TESTING WALLET ENDPOINTS ===")
        
        # Test get wallet
        success, wallet_data = self.run_test("Get Wallet", "GET", "wallet", 200)
        
        if success and wallet_data:
            print(f"   Initial balance: ${wallet_data.get('balance', 0)}")
            return wallet_data
        
        return None

    def test_bet_endpoints(self, odds_data):
        """Test bet-related endpoints"""
        print("\n=== TESTING BET ENDPOINTS ===")
        
        # Test get all bets (should be empty initially)
        self.run_test("Get All Bets", "GET", "bets", 200)
        
        # Test get active bets
        self.run_test("Get Active Bets", "GET", "bets/active", 200)
        
        # Test get bet history
        self.run_test("Get Bet History", "GET", "bets/history", 200)
        
        # Test placing a bet if we have odds data
        if odds_data and len(odds_data) > 0:
            game = odds_data[0]
            if game.get('bookmakers') and len(game['bookmakers']) > 0:
                bookmaker = game['bookmakers'][0]
                h2h_market = None
                
                for market in bookmaker.get('markets', []):
                    if market.get('key') == 'h2h':
                        h2h_market = market
                        break
                
                if h2h_market and h2h_market.get('outcomes'):
                    outcome = h2h_market['outcomes'][0]
                    
                    bet_data = {
                        "event_id": game['id'],
                        "sport_key": "americanfootball_nfl",
                        "sport_title": "NFL",
                        "home_team": game['home_team'],
                        "away_team": game['away_team'],
                        "selected_team": outcome['name'],
                        "bet_type": "h2h",
                        "odds": outcome['price'],
                        "amount": 10.0,
                        "potential_payout": 20.0,
                        "commence_time": game.get('commence_time')
                    }
                    
                    success, bet_response = self.run_test("Place Bet", "POST", "bets", 200, bet_data)
                    
                    if success and bet_response:
                        bet_id = bet_response.get('bet', {}).get('id')
                        print(f"   Placed bet with ID: {bet_id}")
                        
                        # Test bet operations with the placed bet
                        if bet_id:
                            # Test settle bet as won
                            self.run_test("Settle Bet Won", "PATCH", f"bets/{bet_id}/settle", 200, params={"result": "won"})
                            
                            # Place another bet for cancel test
                            success2, bet_response2 = self.run_test("Place Second Bet", "POST", "bets", 200, bet_data)
                            if success2:
                                bet_id2 = bet_response2.get('bet', {}).get('id')
                                if bet_id2:
                                    # Test cancel bet
                                    self.run_test("Cancel Bet", "DELETE", f"bets/{bet_id2}", 200)
                    
                    return True
        
        print("   No valid odds data available for bet testing")
        return False

    def test_stats_endpoint(self):
        """Test stats endpoint"""
        print("\n=== TESTING STATS ENDPOINT ===")
        
        success, stats_data = self.run_test("Get Stats", "GET", "stats", 200)
        
        if success and stats_data:
            print(f"   Total bets: {stats_data.get('total_bets', 0)}")
            print(f"   Win rate: {stats_data.get('win_rate', 0)}%")
        
        return stats_data

    def run_all_tests(self):
        """Run comprehensive API tests"""
        print("🚀 Starting Sports Betting API Tests")
        print(f"Testing against: {self.base_url}")
        
        # Test health endpoints
        self.test_health_endpoints()
        
        # Test sports endpoints
        sports = self.test_sports_endpoints()
        
        # Test odds endpoints
        odds_data = self.test_odds_endpoints()
        
        # Test wallet endpoints
        wallet = self.test_wallet_endpoints()
        
        # Test bet endpoints
        self.test_bet_endpoints(odds_data)
        
        # Test stats endpoint
        self.test_stats_endpoint()
        
        # Print final results
        print(f"\n📊 Final Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        # Save detailed results
        results = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "success_rate": (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0,
            "test_details": self.test_results
        }
        
        with open('/app/backend_test_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        
        return self.tests_passed == self.tests_run

def main():
    tester = SportsAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())