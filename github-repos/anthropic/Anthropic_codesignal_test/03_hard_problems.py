"""
================================================================================
ANTHROPIC CODESIGNAL PRACTICE - HARD PROBLEMS
================================================================================

These problems are closest to actual Anthropic CodeSignal assessments:
- Complex nested data structures
- Multiple interacting systems
- Time-sensitive operations with TTL
- Backup/restore functionality

Target time: 60-90 minutes each (all 4 levels)
================================================================================
"""

from collections import defaultdict
import bisect
import copy

# ==============================================================================
# PROBLEM 7: IN-MEMORY DATABASE (FULL VERSION)
# ==============================================================================
"""
This is the most commonly reported Anthropic problem!

Level 1: SET, GET, DELETE operations
Level 2: SCAN with prefix, KEYS pattern matching
Level 3: TTL (time-to-live) with timestamp operations
Level 4: Transactions (BEGIN, COMMIT, ROLLBACK)
"""

class InMemoryDatabase:
    def __init__(self):
        # Main storage: key -> value
        self.data = {}
        
        # TTL tracking: key -> expiration_timestamp
        self.expiry = {}
        
        # Transaction support
        self.transaction_stack = []  # Stack of snapshots
        self.in_transaction = False
    
    def _is_expired(self, key: str, current_time: int) -> bool:
        """Check if key is expired at given time."""
        if key not in self.expiry:
            return False
        return current_time >= self.expiry[key]
    
    def _cleanup_key(self, key: str) -> None:
        """Remove key from both data and expiry."""
        if key in self.data:
            del self.data[key]
        if key in self.expiry:
            del self.expiry[key]
    
    # ==================== LEVEL 1 ====================
    
    def set(self, key: str, value: str) -> None:
        """
        Set key to value.
        If key exists, overwrite (and clear any TTL).
        """
        self.data[key] = value
        # Clear TTL when setting without explicit TTL
        if key in self.expiry:
            del self.expiry[key]
    
    def get(self, key: str) -> str | None:
        """
        Get value for key.
        Return None if key doesn't exist.
        """
        return self.data.get(key)
    
    def delete(self, key: str) -> bool:
        """
        Delete key.
        Return True if key existed and was deleted.
        """
        if key in self.data:
            self._cleanup_key(key)
            return True
        return False
    
    def exists(self, key: str) -> bool:
        """Check if key exists."""
        return key in self.data
    
    def count(self) -> int:
        """Return total number of keys."""
        return len(self.data)
    
    # ==================== LEVEL 2 ====================
    
    def scan(self, prefix: str) -> list[str]:
        """
        Return all keys starting with prefix.
        Return in lexicographical (alphabetical) order.
        """
        result = [k for k in self.data if k.startswith(prefix)]
        result.sort()
        return result
    
    def scan_with_values(self, prefix: str) -> list[tuple[str, str]]:
        """
        Return (key, value) pairs for keys starting with prefix.
        Sort by key lexicographically.
        """
        result = [(k, v) for k, v in self.data.items() if k.startswith(prefix)]
        result.sort(key=lambda x: x[0])
        return result
    
    def keys(self, pattern: str = "*") -> list[str]:
        """
        Return all keys matching pattern.
        Pattern supports * (matches any characters) at start or end.
        
        Examples:
        - "*" matches all keys
        - "user*" matches keys starting with "user"
        - "*name" matches keys ending with "name"
        - "*mid*" matches keys containing "mid"
        """
        result = []
        
        for key in self.data:
            if pattern == "*":
                result.append(key)
            elif pattern.startswith("*") and pattern.endswith("*"):
                # Contains pattern
                middle = pattern[1:-1]
                if middle in key:
                    result.append(key)
            elif pattern.startswith("*"):
                # Ends with pattern
                suffix = pattern[1:]
                if key.endswith(suffix):
                    result.append(key)
            elif pattern.endswith("*"):
                # Starts with pattern
                prefix = pattern[:-1]
                if key.startswith(prefix):
                    result.append(key)
            else:
                # Exact match
                if key == pattern:
                    result.append(key)
        
        result.sort()
        return result
    
    def get_multiple(self, keys: list[str]) -> dict[str, str]:
        """
        Get multiple keys at once.
        Return dict with only existing keys.
        """
        return {k: self.data[k] for k in keys if k in self.data}
    
    def set_multiple(self, items: dict[str, str]) -> int:
        """
        Set multiple key-value pairs.
        Return count of items set.
        """
        for key, value in items.items():
            self.set(key, value)
        return len(items)
    
    # ==================== LEVEL 3 ====================
    
    def set_with_ttl(self, key: str, value: str, ttl: int, 
                     current_time: int) -> None:
        """
        Set key with time-to-live.
        Key expires at current_time + ttl.
        """
        self.data[key] = value
        self.expiry[key] = current_time + ttl
    
    def get_at(self, key: str, current_time: int) -> str | None:
        """
        Get value at specific time.
        Return None if key doesn't exist OR is expired.
        """
        if key not in self.data:
            return None
        
        if self._is_expired(key, current_time):
            self._cleanup_key(key)
            return None
        
        return self.data[key]
    
    def delete_at(self, key: str, current_time: int) -> bool:
        """
        Delete key at specific time.
        Treat expired keys as non-existent.
        """
        if key not in self.data:
            return False
        
        if self._is_expired(key, current_time):
            self._cleanup_key(key)
            return False
        
        self._cleanup_key(key)
        return True
    
    def ttl(self, key: str, current_time: int) -> int | None:
        """
        Get remaining TTL for key.
        Return None if key doesn't exist or has no TTL.
        Return remaining seconds (0 if expired).
        """
        if key not in self.data:
            return None
        
        if key not in self.expiry:
            return None  # No TTL set
        
        remaining = self.expiry[key] - current_time
        return max(0, remaining)
    
    def persist(self, key: str) -> bool:
        """
        Remove TTL from key (make it permanent).
        Return True if key exists and had TTL.
        """
        if key not in self.data:
            return False
        
        if key in self.expiry:
            del self.expiry[key]
            return True
        
        return False
    
    def cleanup_expired(self, current_time: int) -> int:
        """
        Remove all expired keys.
        Return count of removed keys.
        """
        expired_keys = [
            k for k, exp_time in self.expiry.items()
            if current_time >= exp_time
        ]
        
        for key in expired_keys:
            self._cleanup_key(key)
        
        return len(expired_keys)
    
    def scan_at(self, prefix: str, current_time: int) -> list[str]:
        """
        Scan with prefix, excluding expired keys.
        """
        result = []
        for key in self.data:
            if key.startswith(prefix) and not self._is_expired(key, current_time):
                result.append(key)
        result.sort()
        return result
    
    # ==================== LEVEL 4 ====================
    
    def begin(self) -> bool:
        """
        Start a transaction.
        Transactions can be nested.
        """
        # Save current state
        snapshot = {
            'data': dict(self.data),
            'expiry': dict(self.expiry)
        }
        self.transaction_stack.append(snapshot)
        self.in_transaction = True
        return True
    
    def commit(self) -> bool:
        """
        Commit current transaction.
        Return False if no transaction active.
        """
        if not self.transaction_stack:
            return False
        
        # Pop snapshot but keep current state
        self.transaction_stack.pop()
        
        if not self.transaction_stack:
            self.in_transaction = False
        
        return True
    
    def rollback(self) -> bool:
        """
        Rollback current transaction.
        Return False if no transaction active.
        """
        if not self.transaction_stack:
            return False
        
        # Restore state from snapshot
        snapshot = self.transaction_stack.pop()
        self.data = snapshot['data']
        self.expiry = snapshot['expiry']
        
        if not self.transaction_stack:
            self.in_transaction = False
        
        return True
    
    def in_active_transaction(self) -> bool:
        """Check if currently in a transaction."""
        return self.in_transaction
    
    def transaction_depth(self) -> int:
        """Return nesting depth of transactions."""
        return len(self.transaction_stack)


# ==================== TESTS ====================

def test_inmemory_db():
    db = InMemoryDatabase()
    
    # Level 1: Basic operations
    db.set("name", "Pritam")
    assert db.get("name") == "Pritam"
    db.set("name", "Kumar")
    assert db.get("name") == "Kumar"
    assert db.get("unknown") is None
    assert db.exists("name") == True
    assert db.delete("name") == True
    assert db.delete("name") == False
    assert db.count() == 0
    print("✓ Level 1 passed!")
    
    # Level 2: Scan and keys
    db.set("user:1", "Alice")
    db.set("user:2", "Bob")
    db.set("user:10", "Charlie")
    db.set("admin:1", "Admin")
    
    assert db.scan("user:") == ["user:1", "user:10", "user:2"]
    assert db.keys("user*") == ["user:1", "user:10", "user:2"]
    assert db.keys("*:1") == ["admin:1", "user:1"]
    
    result = db.get_multiple(["user:1", "user:2", "missing"])
    assert result == {"user:1": "Alice", "user:2": "Bob"}
    print("✓ Level 2 passed!")
    
    # Level 3: TTL operations
    db2 = InMemoryDatabase()
    db2.set_with_ttl("session", "abc123", ttl=10, current_time=0)
    
    assert db2.get_at("session", current_time=5) == "abc123"
    assert db2.ttl("session", current_time=5) == 5
    assert db2.get_at("session", current_time=10) is None  # Expired
    
    db2.set_with_ttl("temp", "val", ttl=5, current_time=0)
    assert db2.persist("temp") == True
    assert db2.ttl("temp", current_time=100) is None  # No TTL
    assert db2.get("temp") == "val"  # Still exists
    print("✓ Level 3 passed!")
    
    # Level 4: Transactions
    db3 = InMemoryDatabase()
    db3.set("counter", "1")
    
    assert db3.begin() == True
    db3.set("counter", "2")
    assert db3.get("counter") == "2"
    assert db3.rollback() == True
    assert db3.get("counter") == "1"  # Rolled back
    
    db3.begin()
    db3.set("counter", "5")
    db3.begin()  # Nested transaction
    db3.set("counter", "10")
    db3.commit()  # Commit inner
    assert db3.get("counter") == "10"
    db3.rollback()  # Rollback outer
    assert db3.get("counter") == "1"  # Back to original
    print("✓ Level 4 passed!")
    
    print("\n🎉 In-Memory Database: All tests passed!\n")


# ==============================================================================
# PROBLEM 8: BANKING SYSTEM (FULL VERSION)
# ==============================================================================
"""
Another commonly reported Anthropic problem!

Level 1: Create accounts, deposit, withdraw
Level 2: Transfers, transaction history
Level 3: Scheduled payments, interest calculation
Level 4: Account tiers, rewards program
"""

class BankingSystem:
    def __init__(self):
        # account_id -> account info
        self.accounts = {}
        
        # Transaction history: account_id -> list of transactions
        self.transactions = defaultdict(list)
        self.transaction_id = 0
        
        # Scheduled payments: list of (execute_time, from_acc, to_acc, amount)
        self.scheduled_payments = []
        
        # Account tiers and their benefits
        self.tiers = {
            'basic': {'monthly_fee': 10, 'interest_rate': 0.01, 'cashback': 0.00},
            'silver': {'monthly_fee': 5, 'interest_rate': 0.02, 'cashback': 0.01},
            'gold': {'monthly_fee': 0, 'interest_rate': 0.03, 'cashback': 0.02},
            'platinum': {'monthly_fee': 0, 'interest_rate': 0.05, 'cashback': 0.03}
        }
    
    def _record_transaction(self, account_id: str, txn_type: str, 
                            amount: int, timestamp: int, 
                            balance_after: int, details: str = "") -> int:
        """Record a transaction and return transaction ID."""
        self.transaction_id += 1
        txn = {
            'id': self.transaction_id,
            'account_id': account_id,
            'type': txn_type,
            'amount': amount,
            'timestamp': timestamp,
            'balance_after': balance_after,
            'details': details
        }
        self.transactions[account_id].append(txn)
        return self.transaction_id
    
    # ==================== LEVEL 1 ====================
    
    def create_account(self, account_id: str, initial_balance: int = 0) -> bool:
        """
        Create new account.
        Return False if account already exists or initial_balance < 0.
        """
        if account_id in self.accounts or initial_balance < 0:
            return False
        
        self.accounts[account_id] = {
            'id': account_id,
            'balance': initial_balance,
            'tier': 'basic',
            'rewards_points': 0,
            'created_at': 0
        }
        return True
    
    def deposit(self, account_id: str, amount: int, timestamp: int = 0) -> int | None:
        """
        Deposit amount into account.
        Return new balance or None if invalid.
        """
        if account_id not in self.accounts or amount <= 0:
            return None
        
        self.accounts[account_id]['balance'] += amount
        new_balance = self.accounts[account_id]['balance']
        
        self._record_transaction(account_id, 'deposit', amount, 
                                  timestamp, new_balance)
        return new_balance
    
    def withdraw(self, account_id: str, amount: int, timestamp: int = 0) -> int | None:
        """
        Withdraw amount from account.
        Return new balance or None if invalid or insufficient funds.
        """
        if account_id not in self.accounts or amount <= 0:
            return None
        
        if self.accounts[account_id]['balance'] < amount:
            return None
        
        self.accounts[account_id]['balance'] -= amount
        new_balance = self.accounts[account_id]['balance']
        
        self._record_transaction(account_id, 'withdrawal', amount,
                                  timestamp, new_balance)
        return new_balance
    
    def get_balance(self, account_id: str) -> int | None:
        """Get current balance."""
        if account_id not in self.accounts:
            return None
        return self.accounts[account_id]['balance']
    
    # ==================== LEVEL 2 ====================
    
    def transfer(self, from_account: str, to_account: str, 
                 amount: int, timestamp: int = 0) -> bool:
        """
        Transfer amount between accounts.
        Return False if invalid accounts or insufficient funds.
        """
        if from_account not in self.accounts or to_account not in self.accounts:
            return False
        
        if amount <= 0 or self.accounts[from_account]['balance'] < amount:
            return False
        
        # Perform transfer
        self.accounts[from_account]['balance'] -= amount
        self.accounts[to_account]['balance'] += amount
        
        # Record transactions for both accounts
        self._record_transaction(
            from_account, 'transfer_out', amount, timestamp,
            self.accounts[from_account]['balance'],
            f"To: {to_account}"
        )
        self._record_transaction(
            to_account, 'transfer_in', amount, timestamp,
            self.accounts[to_account]['balance'],
            f"From: {from_account}"
        )
        
        return True
    
    def get_transaction_history(self, account_id: str, 
                                 start_time: int = None,
                                 end_time: int = None) -> list | None:
        """
        Get transaction history for account.
        Optionally filter by time range.
        """
        if account_id not in self.accounts:
            return None
        
        history = self.transactions[account_id]
        
        if start_time is None and end_time is None:
            return list(history)
        
        result = []
        for txn in history:
            if start_time is not None and txn['timestamp'] < start_time:
                continue
            if end_time is not None and txn['timestamp'] > end_time:
                continue
            result.append(txn)
        
        return result
    
    def get_statement(self, account_id: str, 
                      start_time: int, end_time: int) -> dict | None:
        """
        Get account statement for period.
        Includes opening balance, closing balance, and transactions.
        """
        if account_id not in self.accounts:
            return None
        
        history = self.get_transaction_history(account_id, start_time, end_time)
        
        # Calculate opening balance (balance before first transaction in range)
        all_history = self.transactions[account_id]
        opening_balance = 0
        
        for txn in all_history:
            if txn['timestamp'] < start_time:
                opening_balance = txn['balance_after']
        
        closing_balance = opening_balance
        if history:
            closing_balance = history[-1]['balance_after']
        
        total_deposits = sum(t['amount'] for t in history if t['type'] == 'deposit')
        total_withdrawals = sum(t['amount'] for t in history if t['type'] == 'withdrawal')
        
        return {
            'account_id': account_id,
            'start_time': start_time,
            'end_time': end_time,
            'opening_balance': opening_balance,
            'closing_balance': closing_balance,
            'total_deposits': total_deposits,
            'total_withdrawals': total_withdrawals,
            'transaction_count': len(history)
        }
    
    # ==================== LEVEL 3 ====================
    
    def schedule_payment(self, from_account: str, to_account: str,
                         amount: int, execute_time: int) -> bool:
        """
        Schedule a future payment.
        Return False if accounts don't exist.
        """
        if from_account not in self.accounts or to_account not in self.accounts:
            return False
        
        if amount <= 0:
            return False
        
        bisect.insort(self.scheduled_payments, 
                      (execute_time, from_account, to_account, amount))
        return True
    
    def process_scheduled_payments(self, current_time: int) -> dict:
        """
        Process all scheduled payments up to current_time.
        Return summary of processed payments.
        """
        successful = 0
        failed = 0
        total_amount = 0
        
        while (self.scheduled_payments and 
               self.scheduled_payments[0][0] <= current_time):
            execute_time, from_acc, to_acc, amount = self.scheduled_payments.pop(0)
            
            if self.transfer(from_acc, to_acc, amount, execute_time):
                successful += 1
                total_amount += amount
            else:
                failed += 1
        
        return {
            'successful': successful,
            'failed': failed,
            'total_amount': total_amount
        }
    
    def apply_interest(self, account_id: str, current_time: int) -> int | None:
        """
        Apply interest based on account tier.
        Return interest amount added.
        """
        if account_id not in self.accounts:
            return None
        
        account = self.accounts[account_id]
        tier = account['tier']
        rate = self.tiers[tier]['interest_rate']
        
        interest = int(account['balance'] * rate)
        
        if interest > 0:
            account['balance'] += interest
            self._record_transaction(
                account_id, 'interest', interest, current_time,
                account['balance'], f"Rate: {rate*100}%"
            )
        
        return interest
    
    def apply_monthly_fees(self, current_time: int) -> dict:
        """
        Apply monthly fees to all accounts based on tier.
        Return summary.
        """
        fees_collected = 0
        accounts_charged = 0
        
        for account_id, account in self.accounts.items():
            tier = account['tier']
            fee = self.tiers[tier]['monthly_fee']
            
            if fee > 0 and account['balance'] >= fee:
                account['balance'] -= fee
                self._record_transaction(
                    account_id, 'fee', fee, current_time,
                    account['balance'], "Monthly maintenance fee"
                )
                fees_collected += fee
                accounts_charged += 1
        
        return {
            'fees_collected': fees_collected,
            'accounts_charged': accounts_charged
        }
    
    # ==================== LEVEL 4 ====================
    
    def upgrade_tier(self, account_id: str, new_tier: str) -> bool:
        """
        Upgrade account to new tier.
        Tier order: basic -> silver -> gold -> platinum
        Can only upgrade, not downgrade.
        """
        if account_id not in self.accounts or new_tier not in self.tiers:
            return False
        
        tier_order = ['basic', 'silver', 'gold', 'platinum']
        current_tier = self.accounts[account_id]['tier']
        
        current_idx = tier_order.index(current_tier)
        new_idx = tier_order.index(new_tier)
        
        if new_idx <= current_idx:
            return False  # Can't downgrade
        
        self.accounts[account_id]['tier'] = new_tier
        return True
    
    def earn_rewards(self, account_id: str, purchase_amount: int,
                     timestamp: int = 0) -> int:
        """
        Earn cashback rewards on a purchase.
        Return points earned.
        """
        if account_id not in self.accounts:
            return 0
        
        account = self.accounts[account_id]
        tier = account['tier']
        cashback_rate = self.tiers[tier]['cashback']
        
        points = int(purchase_amount * cashback_rate * 100)  # 1 point per cent
        account['rewards_points'] += points
        
        return points
    
    def redeem_rewards(self, account_id: str, points: int,
                       timestamp: int = 0) -> bool:
        """
        Redeem reward points for cash (100 points = $1).
        Return False if insufficient points.
        """
        if account_id not in self.accounts:
            return False
        
        account = self.accounts[account_id]
        
        if account['rewards_points'] < points:
            return False
        
        cash_value = points // 100
        
        account['rewards_points'] -= points
        account['balance'] += cash_value
        
        self._record_transaction(
            account_id, 'rewards_redemption', cash_value, timestamp,
            account['balance'], f"Redeemed {points} points"
        )
        
        return True
    
    def get_top_accounts(self, n: int) -> list[tuple[str, int]]:
        """
        Get top n accounts by balance.
        Return list of (account_id, balance).
        Sort by balance DESC, then account_id ASC.
        """
        accounts_list = [
            (acc_id, acc['balance'])
            for acc_id, acc in self.accounts.items()
        ]
        
        accounts_list.sort(key=lambda x: (-x[1], x[0]))
        return accounts_list[:n]
    
    def get_tier_summary(self) -> dict[str, dict]:
        """
        Get summary of accounts by tier.
        Return dict of tier -> {count, total_balance, avg_balance}
        """
        summary = {tier: {'count': 0, 'total_balance': 0} for tier in self.tiers}
        
        for account in self.accounts.values():
            tier = account['tier']
            summary[tier]['count'] += 1
            summary[tier]['total_balance'] += account['balance']
        
        # Calculate averages
        for tier in summary:
            count = summary[tier]['count']
            if count > 0:
                summary[tier]['avg_balance'] = summary[tier]['total_balance'] // count
            else:
                summary[tier]['avg_balance'] = 0
        
        return summary


# ==================== TESTS ====================

def test_banking_system():
    bank = BankingSystem()
    
    # Level 1: Basic operations
    assert bank.create_account("ACC001", 1000) == True
    assert bank.create_account("ACC001") == False  # Duplicate
    assert bank.create_account("ACC002", 500) == True
    
    assert bank.deposit("ACC001", 500, timestamp=1) == 1500
    assert bank.withdraw("ACC001", 200, timestamp=2) == 1300
    assert bank.withdraw("ACC001", 10000) is None  # Insufficient
    assert bank.get_balance("ACC001") == 1300
    print("✓ Level 1 passed!")
    
    # Level 2: Transfers and history
    assert bank.transfer("ACC001", "ACC002", 300, timestamp=3) == True
    assert bank.get_balance("ACC001") == 1000
    assert bank.get_balance("ACC002") == 800
    
    history = bank.get_transaction_history("ACC001")
    assert len(history) == 3  # deposit, withdraw, transfer_out
    
    statement = bank.get_statement("ACC001", 0, 10)
    assert statement['total_deposits'] == 500
    print("✓ Level 2 passed!")
    
    # Level 3: Scheduled payments and interest
    bank.schedule_payment("ACC001", "ACC002", 100, execute_time=10)
    bank.schedule_payment("ACC001", "ACC002", 50, execute_time=15)
    
    result = bank.process_scheduled_payments(current_time=12)
    assert result['successful'] == 1
    assert bank.get_balance("ACC001") == 900
    
    bank.upgrade_tier("ACC001", "gold")
    interest = bank.apply_interest("ACC001", current_time=20)
    assert interest == 27  # 3% of 900
    print("✓ Level 3 passed!")
    
    # Level 4: Rewards and tiers
    points = bank.earn_rewards("ACC001", purchase_amount=1000)
    assert points == 2000  # 2% cashback for gold tier (1000 * 0.02 * 100 = 2000 points)
    
    assert bank.redeem_rewards("ACC001", 100) == True  # Get $1
    
    top = bank.get_top_accounts(2)
    assert len(top) == 2
    
    summary = bank.get_tier_summary()
    assert summary['gold']['count'] == 1
    print("✓ Level 4 passed!")
    
    print("\n🎉 Banking System: All tests passed!\n")


# ==============================================================================
# PROBLEM 9: CHAT/MESSAGING SYSTEM
# ==============================================================================
"""
Another reported Anthropic problem!

Level 1: Send messages, get messages
Level 2: List messages for user, delete messages
Level 3: Message expiration (TTL)
Level 4: Backup and restore messages
"""

class MessagingSystem:
    def __init__(self):
        # user_id -> list of messages
        self.messages = defaultdict(list)
        self.message_id = 0
        
        # Message lookup: message_id -> message
        self.message_lookup = {}
        
        # Backups: backup_id -> (timestamp, snapshot)
        self.backups = {}
        self.backup_id = 0
    
    # ==================== LEVEL 1 ====================
    
    def send_message(self, from_user: str, to_user: str, 
                     content: str, timestamp: int) -> str:
        """
        Send a message from one user to another.
        Return message_id.
        """
        self.message_id += 1
        msg_id = f"msg_{self.message_id}"
        
        message = {
            'id': msg_id,
            'from': from_user,
            'to': to_user,
            'content': content,
            'timestamp': timestamp,
            'expiry': None,  # For Level 3
            'deleted': False
        }
        
        self.messages[to_user].append(message)
        self.message_lookup[msg_id] = message
        
        return msg_id
    
    def get_message(self, message_id: str) -> dict | None:
        """Get message by ID. Return None if not found or deleted."""
        if message_id not in self.message_lookup:
            return None
        
        message = self.message_lookup[message_id]
        if message['deleted']:
            return None
        
        return message
    
    # ==================== LEVEL 2 ====================
    
    def list_messages(self, user_id: str) -> list[dict]:
        """
        List all non-deleted messages for user.
        Return sorted by timestamp descending (newest first).
        """
        user_messages = self.messages[user_id]
        
        result = [msg for msg in user_messages if not msg['deleted']]
        result.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return result
    
    def list_messages_from(self, user_id: str, from_user: str) -> list[dict]:
        """
        List messages from specific sender.
        """
        user_messages = self.messages[user_id]
        
        result = [
            msg for msg in user_messages 
            if not msg['deleted'] and msg['from'] == from_user
        ]
        result.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return result
    
    def delete_message(self, message_id: str) -> bool:
        """
        Delete a message.
        Return True if deleted, False if not found.
        """
        if message_id not in self.message_lookup:
            return False
        
        message = self.message_lookup[message_id]
        if message['deleted']:
            return False
        
        message['deleted'] = True
        return True
    
    def delete_messages_from(self, user_id: str, from_user: str) -> int:
        """
        Delete all messages from a specific sender.
        Return count of deleted messages.
        """
        count = 0
        for msg in self.messages[user_id]:
            if not msg['deleted'] and msg['from'] == from_user:
                msg['deleted'] = True
                count += 1
        
        return count
    
    # ==================== LEVEL 3 ====================
    
    def send_message_with_expiry(self, from_user: str, to_user: str,
                                  content: str, timestamp: int, 
                                  ttl: int) -> str:
        """
        Send a message that expires after ttl seconds.
        """
        msg_id = self.send_message(from_user, to_user, content, timestamp)
        self.message_lookup[msg_id]['expiry'] = timestamp + ttl
        return msg_id
    
    def get_message_at(self, message_id: str, current_time: int) -> dict | None:
        """
        Get message at specific time.
        Return None if expired or deleted.
        """
        message = self.get_message(message_id)
        if message is None:
            return None
        
        if message['expiry'] is not None and current_time >= message['expiry']:
            return None
        
        return message
    
    def list_messages_at(self, user_id: str, current_time: int) -> list[dict]:
        """
        List non-expired, non-deleted messages for user.
        """
        user_messages = self.messages[user_id]
        
        result = []
        for msg in user_messages:
            if msg['deleted']:
                continue
            if msg['expiry'] is not None and current_time >= msg['expiry']:
                continue
            result.append(msg)
        
        result.sort(key=lambda x: x['timestamp'], reverse=True)
        return result
    
    def cleanup_expired(self, current_time: int) -> int:
        """
        Mark all expired messages as deleted.
        Return count of messages cleaned up.
        """
        count = 0
        
        for msg in self.message_lookup.values():
            if msg['deleted']:
                continue
            if msg['expiry'] is not None and current_time >= msg['expiry']:
                msg['deleted'] = True
                count += 1
        
        return count
    
    # ==================== LEVEL 4 ====================
    
    def create_backup(self, timestamp: int) -> int:
        """
        Create a backup of all non-expired, non-deleted messages.
        Return backup_id.
        """
        self.backup_id += 1
        
        # Deep copy only active messages
        snapshot = {}
        for user_id, user_messages in self.messages.items():
            active = [
                copy.deepcopy(msg) for msg in user_messages
                if not msg['deleted'] and 
                   (msg['expiry'] is None or timestamp < msg['expiry'])
            ]
            if active:
                snapshot[user_id] = active
        
        self.backups[self.backup_id] = {
            'timestamp': timestamp,
            'messages': snapshot,
            'message_lookup': {
                msg_id: copy.deepcopy(msg)
                for msg_id, msg in self.message_lookup.items()
                if not msg['deleted'] and
                   (msg['expiry'] is None or timestamp < msg['expiry'])
            }
        }
        
        return self.backup_id
    
    def restore_backup(self, backup_id: int, restore_time: int) -> bool:
        """
        Restore from backup.
        Recalculate expiry times based on restore_time.
        Return False if backup doesn't exist.
        """
        if backup_id not in self.backups:
            return False
        
        backup = self.backups[backup_id]
        backup_time = backup['timestamp']
        
        # Restore messages with adjusted expiry
        self.messages = defaultdict(list)
        self.message_lookup = {}
        
        for user_id, user_messages in backup['messages'].items():
            for msg in user_messages:
                msg_copy = copy.deepcopy(msg)
                
                # Adjust expiry time if it exists
                if msg_copy['expiry'] is not None:
                    remaining_ttl = msg_copy['expiry'] - backup_time
                    msg_copy['expiry'] = restore_time + remaining_ttl
                
                self.messages[user_id].append(msg_copy)
                self.message_lookup[msg_copy['id']] = msg_copy
        
        return True
    
    def list_backups(self) -> list[dict]:
        """
        List all backups.
        Return list of {backup_id, timestamp, message_count}.
        """
        result = []
        for bid, backup in self.backups.items():
            count = len(backup['message_lookup'])
            result.append({
                'backup_id': bid,
                'timestamp': backup['timestamp'],
                'message_count': count
            })
        
        result.sort(key=lambda x: x['timestamp'])
        return result
    
    def get_message_count_at(self, user_id: str, current_time: int) -> int:
        """Get count of active messages for user at given time."""
        return len(self.list_messages_at(user_id, current_time))


# ==================== TESTS ====================

def test_messaging_system():
    msg_sys = MessagingSystem()
    
    # Level 1: Basic messaging
    id1 = msg_sys.send_message("Alice", "Bob", "Hello!", timestamp=1)
    id2 = msg_sys.send_message("Charlie", "Bob", "Hi Bob!", timestamp=2)
    
    assert msg_sys.get_message(id1)['content'] == "Hello!"
    assert msg_sys.get_message("invalid") is None
    print("✓ Level 1 passed!")
    
    # Level 2: List and delete
    messages = msg_sys.list_messages("Bob")
    assert len(messages) == 2
    assert messages[0]['timestamp'] == 2  # Newest first
    
    from_alice = msg_sys.list_messages_from("Bob", "Alice")
    assert len(from_alice) == 1
    
    assert msg_sys.delete_message(id1) == True
    assert msg_sys.get_message(id1) is None
    assert len(msg_sys.list_messages("Bob")) == 1
    print("✓ Level 2 passed!")
    
    # Level 3: Message expiration
    msg_sys2 = MessagingSystem()
    exp_id = msg_sys2.send_message_with_expiry("Alice", "Bob", "Expires soon!", 
                                                timestamp=10, ttl=5)
    
    assert msg_sys2.get_message_at(exp_id, current_time=12)['content'] == "Expires soon!"
    assert msg_sys2.get_message_at(exp_id, current_time=15) is None  # Expired
    
    msg_sys2.send_message("Charlie", "Bob", "Permanent", timestamp=10)
    msgs_at_20 = msg_sys2.list_messages_at("Bob", current_time=20)
    assert len(msgs_at_20) == 1  # Only permanent message
    print("✓ Level 3 passed!")
    
    # Level 4: Backup and restore
    msg_sys3 = MessagingSystem()
    msg_sys3.send_message("Alice", "Bob", "Message 1", timestamp=1)
    msg_sys3.send_message("Alice", "Bob", "Message 2", timestamp=2)
    
    backup_id = msg_sys3.create_backup(timestamp=5)
    
    # Add more messages and delete some
    msg_sys3.send_message("Alice", "Bob", "Message 3", timestamp=6)
    msg_sys3.delete_message("msg_1")
    
    assert len(msg_sys3.list_messages("Bob")) == 2  # msg_2 and msg_3
    
    # Restore
    assert msg_sys3.restore_backup(backup_id, restore_time=10) == True
    assert len(msg_sys3.list_messages("Bob")) == 2  # msg_1 and msg_2 restored
    
    backups = msg_sys3.list_backups()
    assert len(backups) == 1
    print("✓ Level 4 passed!")
    
    print("\n🎉 Messaging System: All tests passed!\n")


# ==============================================================================
# RUN ALL HARD TESTS
# ==============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("HARD PROBLEMS - TEST SUITE")
    print("=" * 60 + "\n")
    
    test_inmemory_db()
    test_banking_system()
    test_messaging_system()
    
    print("=" * 60)
    print("ALL HARD PROBLEMS COMPLETED!")
    print("=" * 60)
