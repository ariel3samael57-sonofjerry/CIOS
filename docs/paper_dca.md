# Paper DCA Design: Averaging-Down Within Position-Size Bounds

## 1. Context & Constraints

**Goal:** Enable Dollar-Cost Averaging (DCA) / averaging-down in the paper trading environment while strictly respecting existing position-size bounds and risk limits.

**Current Limitation:**
`PaperBook.buy` currently refuses a second fill on an open pair. This prevents DCA strategies from accumulating additional exposure on an existing position.

**Hard Constraints (Immutable):**
- **Paper Only:** No mainnet, no real wallets, no live trading, no live orders.
- **PaperGuard:** Must remain active.
- **No Secrets:** No `.env`, keys, or secrets in code or docs.
- **Position Bounds:** Must respect `config.max_pos` (per-coin exposure cap).
- **Catastrophic Stop:** Must be measured on the **blended entry price**, not the last fill price.
- **No Live Path Changes:** Do not modify `worker.py` live path or `execution.py`.

## 2. Design Overview

### 2.1. Position Merge Logic in `PaperBook`

To support DCA, `PaperBook` must allow multiple fills on the same coin, provided the total exposure does not exceed `config.max_pos`.

**New Behavior:**
1. **Check Exposure Cap:** Before accepting a new buy order, calculate the current total exposure for the coin.
   - `current_exposure = sum(quantity * entry_price)` for all open positions on that coin.
   - `new_exposure = current_exposure + (order_quantity * order_price)`.
   - If `new_exposure > config.max_pos`, **reject** the order.
2. **Merge Position:** If within bounds, merge the new fill into the existing position.
   - **Blended Entry Price:**
     ```
     blended_entry = (old_quantity * old_entry + new_quantity * new_price) / (old_quantity + new_quantity)
     ```
   - Update the position's `quantity` to `old_quantity + new_quantity`.
   - Update the position's `entry_price` to `blended_entry`.

### 2.2. Catastrophic Stop on Blended Entry

The catastrophic stop-loss must be calculated based on the **blended entry price** to accurately reflect the true average cost basis.

**Stop Calculation:**
- `stop_price = blended_entry * (1 - stop_loss_pct)`
- If `current_price <= stop_price`, trigger a full liquidation of the position.

**Why Blended Entry?**
Using the last fill price for the stop would understate the risk if the position was averaged down. The blended entry represents the true capital at risk.
## 3. Implementation Details

### 3.1. `PaperBook` Changes

**File:** `paper_book.py` (or equivalent)

**Method:** `buy(coin, quantity, price)`

```python
def buy(self, coin: str, quantity: float, price: float) -> bool:
    # 1. Check if position exists
    if coin in self.positions:
        pos = self.positions[coin]
        current_exposure = pos.quantity * pos.entry_price
        new_exposure = current_exposure + (quantity * price)
        
        # 2. Check max position size
        if new_exposure > self.config.max_pos:
            logger.warning(f"Max position size exceeded for {coin}. Rejecting DCA fill.")
            return False
        
        # 3. Merge position
        total_quantity = pos.quantity + quantity
        blended_entry = (pos.quantity * pos.entry_price + quantity * price) / total_quantity
        
        pos.quantity = total_quantity
        pos.entry_price = blended_entry
        pos.last_fill_price = price
    else:
        # New position
        if quantity * price > self.config.max_pos:
            logger.warning(f"Initial position exceeds max size for {coin}.")
            return False
        
        self.positions[coin] = Position(
            coin=coin,
            quantity=quantity,
            entry_price=price,
            last_fill_price=price
        )
    
    return True
```
### 3.2. Stop-Loss Check

**File:** `risk_manager.py` (or equivalent)

**Method:** `check_stops(coin, current_price)`

```python
def check_stops(self, coin: str, current_price: float) -> bool:
    if coin not in self.paper_book.positions:
        return False
    
    pos = self.paper_book.positions[coin]
    stop_price = pos.entry_price * (1 - self.config.stop_loss_pct)
    
    if current_price <= stop_price:
        logger.warning(f"Catastrophic stop triggered for {coin}. Blended entry: {pos.entry_price}, Stop: {stop_price}, Current: {current_price}")
        self.paper_book.sell(coin, pos.quantity, current_price)
        return True
    
    return False
```
## 4. Replay Test Plan

### 4.1. Test Case 1: Basic DCA Within Bounds
- **Setup:** `max_pos = 1000`, `stop_loss_pct = 0.05`
- **Action 1:** Buy 10 units @ $100. Exposure = $1000.
- **Action 2:** Buy 10 units @ $90. Exposure = $1900. **Reject** (exceeds max_pos).
- **Expected:** Second buy rejected. Position remains 10 units @ $100.
### 4.2. Test Case 2: DCA With Lower Initial Position
- **Setup:** `max_pos = 1000`, `stop_loss_pct = 0.05`
- **Action 1:** Buy 5 units @ $100. Exposure = $500.
- **Action 2:** Buy 5 units @ $90. Exposure = $950. **Accept**.
- **Blended Entry:** `(5*100 + 5*90) / 10 = $95`.
- **Action 3:** Price drops to $90.
- **Stop Price:** `$95 * 0.95 = $90.25`.
- **Expected:** Stop **not** triggered ($90 > $90.25 is false, wait, $90 < $90.25, so stop **is** triggered).
  - Correction: Stop price is $90.25. Current price $90. $90 <= $90.25, so stop **is** triggered.
  - Let's adjust: Price drops to $91. $91 > $90.25, stop **not** triggered.
  - Price drops to $90. $90 <= $90.25, stop **triggered**.
### 4.3. Test Case 3: Catastrophic Stop on Blended Entry
- **Setup:** `max_pos = 1000`, `stop_loss_pct = 0.10`
- **Action 1:** Buy 10 units @ $100. Exposure = $1000.
- **Action 2:** Buy 10 units @ $80. Exposure = $1800. **Reject** (exceeds max_pos).
- **Adjustment:** Start with smaller position.
- **Action 1:** Buy 5 units @ $100. Exposure = $500.
- **Action 2:** Buy 5 units @ $80. Exposure = $900. **Accept**.
- **Blended Entry:** `(5*100 + 5*80) / 10 = $90`.
- **Stop Price:** `$90 * 0.90 = $81`.
- **Action 3:** Price drops to $80.
- **Expected:** Stop **triggered** ($80 <= $81). Position liquidated.
### 4.4. Test Case 4: No DCA If Max Pos Already Reached
- **Setup:** `max_pos = 1000`
- **Action 1:** Buy 10 units @ $100. Exposure = $1000.
- **Action 2:** Buy 1 unit @ $90. Exposure = $1090. **Reject**.
- **Expected:** Second buy rejected. Position remains 10 units @ $100.
## 5. Verification

1. **Unit Tests:** Verify `PaperBook.buy
