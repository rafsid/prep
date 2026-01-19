"""
================================================================================
ANTHROPIC CODESIGNAL PRACTICE - VERY HARD PROBLEMS
================================================================================

These are the most challenging problems:
- Complex state management
- Multiple interacting subsystems
- Performance-sensitive operations
- Edge case heavy

Target time: 90+ minutes (you may not finish all 4 levels)
Practice these to build speed and accuracy!
================================================================================
"""

from collections import defaultdict
import bisect
import copy
import heapq

# ==============================================================================
# PROBLEM 10: ORDER BOOK (TRADING SYSTEM)
# ==============================================================================
"""
Implement a trading system order book.

Level 1: Place buy/sell orders
Level 2: Match orders and execute trades
Level 3: Order modification and cancellation
Level 4: Market orders, order history, top of book
"""

class OrderBook:
    def __init__(self):
        # Buy orders: max-heap by price (negate for max-heap behavior)
        # Each entry: (-price, timestamp, order_id, quantity, user_id)
        self.buy_orders = []
        
        # Sell orders: min-heap by price
        # Each entry: (price, timestamp, order_id, quantity, user_id)
        self.sell_orders = []
        
        # Order lookup: order_id -> order info
        self.orders = {}
        self.order_id = 0
        
        # Trade history
        self.trades = []
        self.trade_id = 0
        
        # User positions: user_id -> quantity held
        self.positions = defaultdict(int)
        
        # User balances: user_id -> cash balance
        self.balances = defaultdict(int)
    
    def _generate_order_id(self) -> str:
        self.order_id += 1
        return f"ORD_{self.order_id}"
    
    def _generate_trade_id(self) -> str:
        self.trade_id += 1
        return f"TRD_{self.trade_id}"
    
    # ==================== LEVEL 1 ====================
    
    def place_buy_order(self, user_id: str, price: int, 
                        quantity: int, timestamp: int) -> str:
        """
        Place a limit buy order.
        Return order_id.
        """
        order_id = self._generate_order_id()
        
        order = {
            'id': order_id,
            'user_id': user_id,
            'side': 'buy',
            'price': price,
            'quantity': quantity,
            'remaining': quantity,
            'timestamp': timestamp,
            'status': 'open'
        }
        
        self.orders[order_id] = order
        
        # Add to buy heap (negate price for max-heap)
        heapq.heappush(self.buy_orders, 
                       (-price, timestamp, order_id, quantity, user_id))
        
        return order_id
    
    def place_sell_order(self, user_id: str, price: int,
                         quantity: int, timestamp: int) -> str:
        """
        Place a limit sell order.
        Return order_id.
        """
        order_id = self._generate_order_id()
        
        order = {
            'id': order_id,
            'user_id': user_id,
            'side': 'sell',
            'price': price,
            'quantity': quantity,
            'remaining': quantity,
            'timestamp': timestamp,
            'status': 'open'
        }
        
        self.orders[order_id] = order
        
        # Add to sell heap (min-heap by price)
        heapq.heappush(self.sell_orders,
                       (price, timestamp, order_id, quantity, user_id))
        
        return order_id
    
    def get_order(self, order_id: str) -> dict | None:
        """Get order by ID."""
        return self.orders.get(order_id)
    
    # ==================== LEVEL 2 ====================
    
    def match_orders(self, timestamp: int) -> list[dict]:
        """
        Match buy and sell orders.
        Execute trades when buy_price >= sell_price.
        Price is determined by the older order.
        Return list of executed trades.
        """
        trades = []
        
        while self.buy_orders and self.sell_orders:
            # Get best buy (highest price)
            buy_neg_price, buy_ts, buy_id, _, buy_user = self.buy_orders[0]
            buy_price = -buy_neg_price
            buy_order = self.orders.get(buy_id)
            
            # Get best sell (lowest price)
            sell_price, sell_ts, sell_id, _, sell_user = self.sell_orders[0]
            sell_order = self.orders.get(sell_id)
            
            # Skip cancelled/filled orders
            if buy_order is None or buy_order['status'] != 'open':
                heapq.heappop(self.buy_orders)
                continue
            if sell_order is None or sell_order['status'] != 'open':
                heapq.heappop(self.sell_orders)
                continue
            
            # Check if orders can match
            if buy_price < sell_price:
                break  # No match possible
            
            # Execute trade
            # Price is from the older order (price-time priority)
            exec_price = sell_price if sell_ts < buy_ts else buy_price
            exec_qty = min(buy_order['remaining'], sell_order['remaining'])
            
            # Record trade
            trade = {
                'id': self._generate_trade_id(),
                'buy_order_id': buy_id,
                'sell_order_id': sell_id,
                'buyer': buy_user,
                'seller': sell_user,
                'price': exec_price,
                'quantity': exec_qty,
                'timestamp': timestamp
            }
            trades.append(trade)
            self.trades.append(trade)
            
            # Update orders
            buy_order['remaining'] -= exec_qty
            sell_order['remaining'] -= exec_qty
            
            # Update positions and balances
            self.positions[buy_user] += exec_qty
            self.positions[sell_user] -= exec_qty
            self.balances[buy_user] -= exec_price * exec_qty
            self.balances[sell_user] += exec_price * exec_qty
            
            # Update order status
            if buy_order['remaining'] == 0:
                buy_order['status'] = 'filled'
                heapq.heappop(self.buy_orders)
            
            if sell_order['remaining'] == 0:
                sell_order['status'] = 'filled'
                heapq.heappop(self.sell_orders)
        
        return trades
    
    def place_and_match(self, user_id: str, side: str, price: int,
                        quantity: int, timestamp: int) -> tuple[str, list[dict]]:
        """
        Place order and immediately try to match.
        Return (order_id, list of trades).
        """
        if side == 'buy':
            order_id = self.place_buy_order(user_id, price, quantity, timestamp)
        else:
            order_id = self.place_sell_order(user_id, price, quantity, timestamp)
        
        trades = self.match_orders(timestamp)
        return order_id, trades
    
    # ==================== LEVEL 3 ====================
    
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an open order.
        Return True if cancelled, False if not found or already closed.
        """
        if order_id not in self.orders:
            return False
        
        order = self.orders[order_id]
        if order['status'] != 'open':
            return False
        
        order['status'] = 'cancelled'
        return True
    
    def modify_order(self, order_id: str, new_price: int = None,
                     new_quantity: int = None, timestamp: int = 0) -> bool:
        """
        Modify an open order.
        Changing price or increasing quantity creates a new order.
        Return True if modified, False if not found or already closed.
        """
        if order_id not in self.orders:
            return False
        
        order = self.orders[order_id]
        if order['status'] != 'open':
            return False
        
        # If only reducing quantity, just update
        if new_price is None and new_quantity is not None:
            if new_quantity < order['remaining']:
                order['remaining'] = new_quantity
                order['quantity'] = new_quantity
                return True
        
        # Otherwise, cancel and create new order
        self.cancel_order(order_id)
        
        price = new_price if new_price is not None else order['price']
        quantity = new_quantity if new_quantity is not None else order['remaining']
        
        if order['side'] == 'buy':
            self.place_buy_order(order['user_id'], price, quantity, timestamp)
        else:
            self.place_sell_order(order['user_id'], price, quantity, timestamp)
        
        return True
    
    def get_open_orders(self, user_id: str = None) -> list[dict]:
        """
        Get all open orders, optionally filtered by user.
        """
        result = []
        for order in self.orders.values():
            if order['status'] != 'open':
                continue
            if user_id is not None and order['user_id'] != user_id:
                continue
            result.append(order)
        
        result.sort(key=lambda x: x['timestamp'])
        return result
    
    # ==================== LEVEL 4 ====================
    
    def place_market_order(self, user_id: str, side: str, 
                           quantity: int, timestamp: int) -> list[dict]:
        """
        Place a market order (execute immediately at best available price).
        Return list of trades executed.
        """
        trades = []
        remaining = quantity
        
        if side == 'buy':
            # Match against sell orders
            while remaining > 0 and self.sell_orders:
                sell_price, sell_ts, sell_id, _, sell_user = self.sell_orders[0]
                sell_order = self.orders.get(sell_id)
                
                if sell_order is None or sell_order['status'] != 'open':
                    heapq.heappop(self.sell_orders)
                    continue
                
                exec_qty = min(remaining, sell_order['remaining'])
                exec_price = sell_price
                
                trade = {
                    'id': self._generate_trade_id(),
                    'buy_order_id': 'MARKET',
                    'sell_order_id': sell_id,
                    'buyer': user_id,
                    'seller': sell_user,
                    'price': exec_price,
                    'quantity': exec_qty,
                    'timestamp': timestamp
                }
                trades.append(trade)
                self.trades.append(trade)
                
                remaining -= exec_qty
                sell_order['remaining'] -= exec_qty
                
                self.positions[user_id] += exec_qty
                self.positions[sell_user] -= exec_qty
                self.balances[user_id] -= exec_price * exec_qty
                self.balances[sell_user] += exec_price * exec_qty
                
                if sell_order['remaining'] == 0:
                    sell_order['status'] = 'filled'
                    heapq.heappop(self.sell_orders)
        
        else:  # sell
            # Match against buy orders
            while remaining > 0 and self.buy_orders:
                buy_neg_price, buy_ts, buy_id, _, buy_user = self.buy_orders[0]
                buy_price = -buy_neg_price
                buy_order = self.orders.get(buy_id)
                
                if buy_order is None or buy_order['status'] != 'open':
                    heapq.heappop(self.buy_orders)
                    continue
                
                exec_qty = min(remaining, buy_order['remaining'])
                exec_price = buy_price
                
                trade = {
                    'id': self._generate_trade_id(),
                    'buy_order_id': buy_id,
                    'sell_order_id': 'MARKET',
                    'buyer': buy_user,
                    'seller': user_id,
                    'price': exec_price,
                    'quantity': exec_qty,
                    'timestamp': timestamp
                }
                trades.append(trade)
                self.trades.append(trade)
                
                remaining -= exec_qty
                buy_order['remaining'] -= exec_qty
                
                self.positions[buy_user] += exec_qty
                self.positions[user_id] -= exec_qty
                self.balances[buy_user] -= exec_price * exec_qty
                self.balances[user_id] += exec_price * exec_qty
                
                if buy_order['remaining'] == 0:
                    buy_order['status'] = 'filled'
                    heapq.heappop(self.buy_orders)
        
        return trades
    
    def get_top_of_book(self) -> dict:
        """
        Get best bid (highest buy) and best ask (lowest sell).
        Return {best_bid, best_bid_qty, best_ask, best_ask_qty}.
        """
        best_bid = None
        best_bid_qty = 0
        best_ask = None
        best_ask_qty = 0
        
        # Find best bid
        temp_buys = list(self.buy_orders)
        while temp_buys:
            neg_price, _, order_id, _, _ = heapq.heappop(temp_buys)
            order = self.orders.get(order_id)
            if order and order['status'] == 'open':
                best_bid = -neg_price
                best_bid_qty = order['remaining']
                break
        
        # Find best ask
        temp_sells = list(self.sell_orders)
        while temp_sells:
            price, _, order_id, _, _ = heapq.heappop(temp_sells)
            order = self.orders.get(order_id)
            if order and order['status'] == 'open':
                best_ask = price
                best_ask_qty = order['remaining']
                break
        
        return {
            'best_bid': best_bid,
            'best_bid_qty': best_bid_qty,
            'best_ask': best_ask,
            'best_ask_qty': best_ask_qty,
            'spread': (best_ask - best_bid) if (best_bid and best_ask) else None
        }
    
    def get_trade_history(self, user_id: str = None, 
                          limit: int = None) -> list[dict]:
        """
        Get trade history, optionally filtered by user.
        Most recent first.
        """
        if user_id is None:
            trades = list(self.trades)
        else:
            trades = [
                t for t in self.trades
                if t['buyer'] == user_id or t['seller'] == user_id
            ]
        
        trades.sort(key=lambda x: x['timestamp'], reverse=True)
        
        if limit:
            trades = trades[:limit]
        
        return trades
    
    def get_portfolio(self, user_id: str) -> dict:
        """Get user's portfolio (position and balance)."""
        return {
            'user_id': user_id,
            'position': self.positions[user_id],
            'balance': self.balances[user_id]
        }


# ==================== TESTS ====================

def test_order_book():
    ob = OrderBook()
    
    # Level 1: Place orders
    buy1 = ob.place_buy_order("Alice", price=100, quantity=10, timestamp=1)
    buy2 = ob.place_buy_order("Bob", price=99, quantity=5, timestamp=2)
    sell1 = ob.place_sell_order("Charlie", price=101, quantity=8, timestamp=3)
    
    assert ob.get_order(buy1)['price'] == 100
    assert ob.get_order(sell1)['side'] == 'sell'
    print("✓ Level 1 passed!")
    
    # Level 2: Matching
    # No match yet (buy 100 < sell 101)
    trades = ob.match_orders(timestamp=4)
    assert len(trades) == 0
    
    # Place matching order
    sell2 = ob.place_sell_order("Dave", price=99, quantity=5, timestamp=5)
    trades = ob.match_orders(timestamp=5)
    assert len(trades) == 1
    assert trades[0]['price'] == 100  # Buy order is older, so its price is used
    print("✓ Level 2 passed!")
    
    # Level 3: Cancel and modify
    ob2 = OrderBook()
    order = ob2.place_buy_order("Alice", price=100, quantity=10, timestamp=1)
    assert ob2.cancel_order(order) == True
    assert ob2.get_order(order)['status'] == 'cancelled'
    
    order2 = ob2.place_buy_order("Bob", price=100, quantity=10, timestamp=2)
    ob2.modify_order(order2, new_price=105, timestamp=3)
    
    open_orders = ob2.get_open_orders()
    assert len(open_orders) == 1
    assert open_orders[0]['price'] == 105
    print("✓ Level 3 passed!")
    
    # Level 4: Market orders and top of book
    ob3 = OrderBook()
    ob3.place_buy_order("Alice", price=100, quantity=10, timestamp=1)
    ob3.place_buy_order("Bob", price=99, quantity=5, timestamp=2)
    ob3.place_sell_order("Charlie", price=102, quantity=8, timestamp=3)
    
    tob = ob3.get_top_of_book()
    assert tob['best_bid'] == 100
    assert tob['best_ask'] == 102
    assert tob['spread'] == 2
    
    # Market sell should match with best bid
    trades = ob3.place_market_order("Dave", "sell", quantity=5, timestamp=4)
    assert len(trades) == 1
    assert trades[0]['price'] == 100
    
    portfolio = ob3.get_portfolio("Dave")
    assert portfolio['position'] == -5  # Sold 5
    print("✓ Level 4 passed!")
    
    print("\n🎉 Order Book: All tests passed!\n")


# ==============================================================================
# PROBLEM 11: SOCIAL NETWORK WITH RECOMMENDATIONS
# ==============================================================================
"""
Build a social network system.

Level 1: Add users, follow/unfollow
Level 2: Get followers, following, mutual friends
Level 3: Post content, news feed
Level 4: Friend recommendations, trending posts
"""

class SocialNetwork:
    def __init__(self):
        # User data: user_id -> user info
        self.users = {}
        
        # Follow relationships
        self.following = defaultdict(set)  # user_id -> set of followed user_ids
        self.followers = defaultdict(set)  # user_id -> set of follower user_ids
        
        # Posts
        self.posts = {}
        self.post_id = 0
        self.user_posts = defaultdict(list)  # user_id -> list of post_ids
        
        # Interactions
        self.likes = defaultdict(set)  # post_id -> set of user_ids who liked
        self.comments = defaultdict(list)  # post_id -> list of comments
    
    # ==================== LEVEL 1 ====================
    
    def add_user(self, user_id: str, name: str) -> bool:
        """Add a new user."""
        if user_id in self.users:
            return False
        
        self.users[user_id] = {
            'id': user_id,
            'name': name,
            'created_at': 0
        }
        return True
    
    def follow(self, follower_id: str, followee_id: str) -> bool:
        """
        User follower_id follows followee_id.
        Return False if either user doesn't exist or already following.
        """
        if follower_id not in self.users or followee_id not in self.users:
            return False
        
        if follower_id == followee_id:
            return False
        
        if followee_id in self.following[follower_id]:
            return False
        
        self.following[follower_id].add(followee_id)
        self.followers[followee_id].add(follower_id)
        return True
    
    def unfollow(self, follower_id: str, followee_id: str) -> bool:
        """Unfollow a user."""
        if followee_id not in self.following[follower_id]:
            return False
        
        self.following[follower_id].remove(followee_id)
        self.followers[followee_id].remove(follower_id)
        return True
    
    def is_following(self, follower_id: str, followee_id: str) -> bool:
        """Check if user is following another."""
        return followee_id in self.following[follower_id]
    
    # ==================== LEVEL 2 ====================
    
    def get_followers(self, user_id: str) -> list[str]:
        """Get list of followers for user."""
        if user_id not in self.users:
            return []
        return sorted(self.followers[user_id])
    
    def get_following(self, user_id: str) -> list[str]:
        """Get list of users that user is following."""
        if user_id not in self.users:
            return []
        return sorted(self.following[user_id])
    
    def get_mutual_followers(self, user1: str, user2: str) -> list[str]:
        """Get users who follow both user1 and user2."""
        followers1 = self.followers[user1]
        followers2 = self.followers[user2]
        return sorted(followers1 & followers2)
    
    def get_mutual_following(self, user1: str, user2: str) -> list[str]:
        """Get users that both user1 and user2 follow."""
        following1 = self.following[user1]
        following2 = self.following[user2]
        return sorted(following1 & following2)
    
    def get_mutual_friends(self, user1: str, user2: str) -> list[str]:
        """
        Get mutual friends (users that both follow each other).
        A friend is someone you follow who also follows you back.
        """
        friends1 = self.following[user1] & self.followers[user1]
        friends2 = self.following[user2] & self.followers[user2]
        return sorted(friends1 & friends2)
    
    def get_follower_count(self, user_id: str) -> int:
        """Get number of followers."""
        return len(self.followers[user_id])
    
    def get_following_count(self, user_id: str) -> int:
        """Get number of users being followed."""
        return len(self.following[user_id])
    
    # ==================== LEVEL 3 ====================
    
    def create_post(self, user_id: str, content: str, timestamp: int) -> str | None:
        """Create a post. Return post_id or None if user doesn't exist."""
        if user_id not in self.users:
            return None
        
        self.post_id += 1
        post_id = f"POST_{self.post_id}"
        
        self.posts[post_id] = {
            'id': post_id,
            'user_id': user_id,
            'content': content,
            'timestamp': timestamp,
            'like_count': 0,
            'comment_count': 0
        }
        
        self.user_posts[user_id].append(post_id)
        return post_id
    
    def like_post(self, user_id: str, post_id: str) -> bool:
        """Like a post."""
        if user_id not in self.users or post_id not in self.posts:
            return False
        
        if user_id in self.likes[post_id]:
            return False  # Already liked
        
        self.likes[post_id].add(user_id)
        self.posts[post_id]['like_count'] += 1
        return True
    
    def unlike_post(self, user_id: str, post_id: str) -> bool:
        """Unlike a post."""
        if user_id not in self.likes[post_id]:
            return False
        
        self.likes[post_id].remove(user_id)
        self.posts[post_id]['like_count'] -= 1
        return True
    
    def get_feed(self, user_id: str, limit: int = 10) -> list[dict]:
        """
        Get news feed for user.
        Shows posts from followed users, sorted by timestamp (newest first).
        """
        if user_id not in self.users:
            return []
        
        # Collect posts from followed users
        feed_posts = []
        for followed_id in self.following[user_id]:
            for post_id in self.user_posts[followed_id]:
                feed_posts.append(self.posts[post_id])
        
        # Sort by timestamp descending
        feed_posts.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return feed_posts[:limit]
    
    def get_user_posts(self, user_id: str, limit: int = 10) -> list[dict]:
        """Get posts by a specific user."""
        posts = [self.posts[pid] for pid in self.user_posts[user_id]]
        posts.sort(key=lambda x: x['timestamp'], reverse=True)
        return posts[:limit]
    
    # ==================== LEVEL 4 ====================
    
    def get_friend_recommendations(self, user_id: str, limit: int = 5) -> list[tuple[str, int]]:
        """
        Recommend friends based on mutual connections.
        Score = number of mutual friends.
        Return list of (user_id, score) sorted by score desc, then user_id asc.
        Exclude users already being followed.
        """
        if user_id not in self.users:
            return []
        
        # Count mutual friends with each potential friend
        scores = defaultdict(int)
        
        for followed_id in self.following[user_id]:
            # Friends of friends
            for fof in self.following[followed_id]:
                if fof != user_id and fof not in self.following[user_id]:
                    scores[fof] += 1
        
        # Also consider users who follow the same people
        for followed_id in self.following[user_id]:
            for other_follower in self.followers[followed_id]:
                if other_follower != user_id and other_follower not in self.following[user_id]:
                    scores[other_follower] += 1
        
        # Sort by score desc, then user_id asc
        recommendations = list(scores.items())
        recommendations.sort(key=lambda x: (-x[1], x[0]))
        
        return recommendations[:limit]
    
    def get_trending_posts(self, time_window_start: int,
                           time_window_end: int, limit: int = 10) -> list[dict]:
        """
        Get trending posts within time window.
        Trending score = likes + 2*comments (comments weighted more).
        """
        trending = []
        
        for post in self.posts.values():
            if time_window_start <= post['timestamp'] <= time_window_end:
                score = post['like_count'] + 2 * post['comment_count']
                trending.append((score, post))
        
        # Sort by score desc, then timestamp desc
        trending.sort(key=lambda x: (-x[0], -x[1]['timestamp']))
        
        return [post for score, post in trending[:limit]]
    
    def get_popular_users(self, limit: int = 10) -> list[tuple[str, int]]:
        """
        Get most popular users by follower count.
        Return list of (user_id, follower_count).
        """
        users_with_followers = [
            (uid, len(self.followers[uid]))
            for uid in self.users
        ]
        
        users_with_followers.sort(key=lambda x: (-x[1], x[0]))
        return users_with_followers[:limit]
    
    def get_engagement_stats(self, user_id: str) -> dict | None:
        """Get engagement statistics for a user."""
        if user_id not in self.users:
            return None
        
        total_likes = 0
        total_comments = 0
        post_count = len(self.user_posts[user_id])
        
        for post_id in self.user_posts[user_id]:
            post = self.posts[post_id]
            total_likes += post['like_count']
            total_comments += post['comment_count']
        
        return {
            'user_id': user_id,
            'post_count': post_count,
            'total_likes': total_likes,
            'total_comments': total_comments,
            'avg_likes_per_post': total_likes / post_count if post_count > 0 else 0,
            'followers': len(self.followers[user_id]),
            'following': len(self.following[user_id])
        }


# ==================== TESTS ====================

def test_social_network():
    sn = SocialNetwork()
    
    # Level 1: Users and following
    sn.add_user("alice", "Alice")
    sn.add_user("bob", "Bob")
    sn.add_user("charlie", "Charlie")
    sn.add_user("dave", "Dave")
    
    assert sn.follow("alice", "bob") == True
    assert sn.follow("alice", "bob") == False  # Already following
    assert sn.follow("alice", "charlie") == True
    assert sn.is_following("alice", "bob") == True
    assert sn.unfollow("alice", "bob") == True
    assert sn.is_following("alice", "bob") == False
    print("✓ Level 1 passed!")
    
    # Level 2: Followers/following
    sn.follow("alice", "bob")
    sn.follow("bob", "alice")  # Mutual
    sn.follow("charlie", "alice")
    sn.follow("charlie", "bob")
    sn.follow("dave", "alice")
    
    assert "charlie" in sn.get_followers("alice")
    assert "bob" in sn.get_following("alice")
    
    mutual = sn.get_mutual_followers("alice", "bob")
    assert "charlie" in mutual
    print("✓ Level 2 passed!")
    
    # Level 3: Posts and feed
    p1 = sn.create_post("alice", "Hello world!", timestamp=1)
    p2 = sn.create_post("bob", "Hi everyone!", timestamp=2)
    p3 = sn.create_post("alice", "Another post", timestamp=3)
    
    sn.like_post("bob", p1)
    sn.like_post("charlie", p1)
    assert sn.posts[p1]['like_count'] == 2
    
    feed = sn.get_feed("charlie")  # Charlie follows alice and bob
    assert len(feed) == 3
    assert feed[0]['timestamp'] == 3  # Newest first
    print("✓ Level 3 passed!")
    
    # Level 4: Recommendations and trending
    sn2 = SocialNetwork()
    for name in ["a", "b", "c", "d", "e", "f"]:
        sn2.add_user(name, name.upper())
    
    # Create a network
    sn2.follow("a", "b")
    sn2.follow("a", "c")
    sn2.follow("b", "d")
    sn2.follow("c", "d")
    sn2.follow("c", "e")
    
    # "d" and "e" should be recommended to "a" (friends of friends)
    recs = sn2.get_friend_recommendations("a")
    rec_ids = [r[0] for r in recs]
    assert "d" in rec_ids  # Both b and c follow d
    
    popular = sn2.get_popular_users(3)
    assert popular[0][0] == "d"  # Most followers
    print("✓ Level 4 passed!")
    
    print("\n🎉 Social Network: All tests passed!\n")


# ==============================================================================
# PROBLEM 12: DISTRIBUTED KEY-VALUE STORE
# ==============================================================================
"""
Simulate a distributed key-value store with sharding.

Level 1: Basic operations with automatic sharding
Level 2: Get shard info, rebalance
Level 3: Replication across shards
Level 4: Consistency levels, conflict resolution
"""

class DistributedKVStore:
    def __init__(self, num_shards: int = 3, replication_factor: int = 2):
        self.num_shards = num_shards
        self.replication_factor = min(replication_factor, num_shards)
        
        # Each shard stores: key -> (value, version, timestamp)
        self.shards = [dict() for _ in range(num_shards)]
        
        # Track which shard each key is on
        self.key_to_primary_shard = {}
        
        # Shard health status
        self.shard_status = {i: 'healthy' for i in range(num_shards)}
    
    def _get_shard(self, key: str) -> int:
        """Get primary shard for key using consistent hashing."""
        return hash(key) % self.num_shards
    
    def _get_replica_shards(self, primary: int) -> list[int]:
        """Get replica shard indices for a primary shard."""
        replicas = []
        for i in range(1, self.replication_factor):
            replica = (primary + i) % self.num_shards
            replicas.append(replica)
        return replicas
    
    # ==================== LEVEL 1 ====================
    
    def set(self, key: str, value: str, timestamp: int = 0) -> bool:
        """
        Set key-value pair.
        Automatically routes to correct shard.
        """
        shard_id = self._get_shard(key)
        
        if self.shard_status[shard_id] != 'healthy':
            return False
        
        # Get current version or start at 0
        if key in self.shards[shard_id]:
            current_version = self.shards[shard_id][key]['version']
        else:
            current_version = 0
        
        self.shards[shard_id][key] = {
            'value': value,
            'version': current_version + 1,
            'timestamp': timestamp
        }
        
        self.key_to_primary_shard[key] = shard_id
        return True
    
    def get(self, key: str) -> str | None:
        """
        Get value for key.
        Routes to correct shard.
        """
        shard_id = self._get_shard(key)
        
        if self.shard_status[shard_id] != 'healthy':
            # Try replicas
            for replica in self._get_replica_shards(shard_id):
                if self.shard_status[replica] == 'healthy':
                    if key in self.shards[replica]:
                        return self.shards[replica][key]['value']
            return None
        
        if key not in self.shards[shard_id]:
            return None
        
        return self.shards[shard_id][key]['value']
    
    def delete(self, key: str) -> bool:
        """Delete key from store."""
        shard_id = self._get_shard(key)
        
        if key in self.shards[shard_id]:
            del self.shards[shard_id][key]
            if key in self.key_to_primary_shard:
                del self.key_to_primary_shard[key]
            return True
        
        return False
    
    # ==================== LEVEL 2 ====================
    
    def get_shard_info(self, shard_id: int) -> dict | None:
        """Get information about a shard."""
        if shard_id < 0 or shard_id >= self.num_shards:
            return None
        
        return {
            'shard_id': shard_id,
            'status': self.shard_status[shard_id],
            'key_count': len(self.shards[shard_id]),
            'replicas': self._get_replica_shards(shard_id)
        }
    
    def get_all_shards_info(self) -> list[dict]:
        """Get info for all shards."""
        return [self.get_shard_info(i) for i in range(self.num_shards)]
    
    def get_key_location(self, key: str) -> dict:
        """Get which shard a key is on."""
        primary = self._get_shard(key)
        replicas = self._get_replica_shards(primary)
        
        return {
            'key': key,
            'primary_shard': primary,
            'replica_shards': replicas,
            'exists': key in self.shards[primary]
        }
    
    def rebalance(self) -> dict:
        """
        Rebalance keys across shards.
        Returns count of keys moved.
        """
        keys_moved = 0
        
        # Check each key is on correct shard
        for shard_id, shard in enumerate(self.shards):
            keys_to_move = []
            
            for key in list(shard.keys()):
                correct_shard = self._get_shard(key)
                if correct_shard != shard_id:
                    keys_to_move.append(key)
            
            for key in keys_to_move:
                correct_shard = self._get_shard(key)
                self.shards[correct_shard][key] = shard[key]
                del shard[key]
                keys_moved += 1
        
        return {'keys_moved': keys_moved}
    
    # ==================== LEVEL 3 ====================
    
    def set_with_replication(self, key: str, value: str, 
                              timestamp: int = 0) -> dict:
        """
        Set value with replication to replica shards.
        Returns status of write to each shard.
        """
        primary = self._get_shard(key)
        replicas = self._get_replica_shards(primary)
        
        results = {'primary': None, 'replicas': []}
        
        # Write to primary
        if self.shard_status[primary] == 'healthy':
            self.set(key, value, timestamp)
            results['primary'] = {'shard': primary, 'status': 'success'}
        else:
            results['primary'] = {'shard': primary, 'status': 'failed'}
        
        # Replicate to replicas
        for replica in replicas:
            if self.shard_status[replica] == 'healthy':
                # Get version from primary
                if key in self.shards[primary]:
                    version = self.shards[primary][key]['version']
                else:
                    version = 1
                
                self.shards[replica][key] = {
                    'value': value,
                    'version': version,
                    'timestamp': timestamp
                }
                results['replicas'].append({'shard': replica, 'status': 'success'})
            else:
                results['replicas'].append({'shard': replica, 'status': 'failed'})
        
        return results
    
    def mark_shard_unhealthy(self, shard_id: int) -> bool:
        """Mark a shard as unhealthy (simulating failure)."""
        if shard_id < 0 or shard_id >= self.num_shards:
            return False
        
        self.shard_status[shard_id] = 'unhealthy'
        return True
    
    def mark_shard_healthy(self, shard_id: int) -> bool:
        """Mark a shard as healthy."""
        if shard_id < 0 or shard_id >= self.num_shards:
            return False
        
        self.shard_status[shard_id] = 'healthy'
        return True
    
    def get_from_replica(self, key: str) -> tuple[str | None, int]:
        """
        Get value from any available replica.
        Returns (value, shard_id) or (None, -1) if not found.
        """
        primary = self._get_shard(key)
        all_shards = [primary] + self._get_replica_shards(primary)
        
        for shard_id in all_shards:
            if self.shard_status[shard_id] == 'healthy':
                if key in self.shards[shard_id]:
                    return (self.shards[shard_id][key]['value'], shard_id)
        
        return (None, -1)
    
    # ==================== LEVEL 4 ====================
    
    def set_with_consistency(self, key: str, value: str, timestamp: int,
                              consistency: str = 'one') -> dict:
        """
        Set with different consistency levels:
        - 'one': Write to at least one shard
        - 'quorum': Write to majority of shards
        - 'all': Write to all shards
        
        Returns success status and write count.
        """
        primary = self._get_shard(key)
        replicas = self._get_replica_shards(primary)
        all_shards = [primary] + replicas
        
        success_count = 0
        total_shards = len(all_shards)
        quorum = total_shards // 2 + 1
        
        for shard_id in all_shards:
            if self.shard_status[shard_id] == 'healthy':
                if key in self.shards[shard_id]:
                    version = self.shards[shard_id][key]['version'] + 1
                else:
                    version = 1
                
                self.shards[shard_id][key] = {
                    'value': value,
                    'version': version,
                    'timestamp': timestamp
                }
                success_count += 1
        
        # Check consistency requirement
        if consistency == 'one':
            success = success_count >= 1
        elif consistency == 'quorum':
            success = success_count >= quorum
        else:  # 'all'
            success = success_count == total_shards
        
        return {
            'success': success,
            'writes': success_count,
            'total_shards': total_shards,
            'consistency': consistency
        }
    
    def get_with_consistency(self, key: str, consistency: str = 'one') -> dict:
        """
        Get with different consistency levels.
        For quorum/all, verifies value matches across shards.
        """
        primary = self._get_shard(key)
        replicas = self._get_replica_shards(primary)
        all_shards = [primary] + replicas
        
        values = []
        for shard_id in all_shards:
            if self.shard_status[shard_id] == 'healthy':
                if key in self.shards[shard_id]:
                    values.append({
                        'shard': shard_id,
                        'value': self.shards[shard_id][key]['value'],
                        'version': self.shards[shard_id][key]['version']
                    })
        
        if not values:
            return {'success': False, 'value': None, 'consistent': False}
        
        # Check consistency
        all_same = all(v['value'] == values[0]['value'] for v in values)
        
        # Return highest version value
        values.sort(key=lambda x: x['version'], reverse=True)
        
        return {
            'success': True,
            'value': values[0]['value'],
            'version': values[0]['version'],
            'consistent': all_same,
            'read_count': len(values)
        }
    
    def resolve_conflicts(self) -> int:
        """
        Resolve conflicts across replicas using highest version.
        Returns count of conflicts resolved.
        """
        conflicts_resolved = 0
        
        for key in list(self.key_to_primary_shard.keys()):
            primary = self._get_shard(key)
            replicas = self._get_replica_shards(primary)
            all_shards = [primary] + replicas
            
            # Find highest version
            highest_version = 0
            latest_data = None
            
            for shard_id in all_shards:
                if key in self.shards[shard_id]:
                    data = self.shards[shard_id][key]
                    if data['version'] > highest_version:
                        highest_version = data['version']
                        latest_data = data
            
            # Sync all shards to latest version
            if latest_data:
                for shard_id in all_shards:
                    if key in self.shards[shard_id]:
                        if self.shards[shard_id][key]['version'] < highest_version:
                            self.shards[shard_id][key] = dict(latest_data)
                            conflicts_resolved += 1
        
        return conflicts_resolved


# ==================== TESTS ====================

def test_distributed_kv():
    kv = DistributedKVStore(num_shards=3, replication_factor=2)
    
    # Level 1: Basic operations
    assert kv.set("key1", "value1") == True
    assert kv.get("key1") == "value1"
    assert kv.delete("key1") == True
    assert kv.get("key1") is None
    print("✓ Level 1 passed!")
    
    # Level 2: Shard info
    kv.set("a", "1")
    kv.set("b", "2")
    kv.set("c", "3")
    
    loc = kv.get_key_location("a")
    assert loc['exists'] == True
    assert 0 <= loc['primary_shard'] < 3
    
    info = kv.get_shard_info(0)
    assert info['status'] == 'healthy'
    print("✓ Level 2 passed!")
    
    # Level 3: Replication
    result = kv.set_with_replication("replicated_key", "replicated_value")
    assert result['primary']['status'] == 'success'
    
    # Simulate shard failure
    primary = kv._get_shard("replicated_key")
    kv.mark_shard_unhealthy(primary)
    
    # Should still be able to read from replica
    value, shard = kv.get_from_replica("replicated_key")
    assert value == "replicated_value"
    assert shard != primary
    
    kv.mark_shard_healthy(primary)
    print("✓ Level 3 passed!")
    
    # Level 4: Consistency
    kv2 = DistributedKVStore(num_shards=3, replication_factor=3)
    
    result = kv2.set_with_consistency("key", "value", timestamp=1, consistency='quorum')
    assert result['success'] == True
    assert result['writes'] >= 2  # At least quorum
    
    read = kv2.get_with_consistency("key", consistency='quorum')
    assert read['success'] == True
    assert read['value'] == "value"
    print("✓ Level 4 passed!")
    
    print("\n🎉 Distributed KV Store: All tests passed!\n")


# ==============================================================================
# RUN ALL VERY HARD TESTS
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("VERY HARD PROBLEMS - TEST SUITE")
    print("=" * 60 + "\n")
    
    test_order_book()
    test_social_network()
    test_distributed_kv()
    
    print("=" * 60)
    print("ALL VERY HARD PROBLEMS COMPLETED!")
    print("=" * 60)
