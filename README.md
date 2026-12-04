# bourse-maroc-tracker

A terminal portfolio tracker for stocks listed on the Casablanca Stock Exchange. All amounts are in Moroccan dirhams (MAD).

- Add a stock (ticker, number of shares, buy price), update its current price, or remove it.
- Show each position with its value and its gain or loss in dirhams and percent, plus portfolio totals.
- Sort the view from the biggest gain to the biggest loss.
- Save every change to `portfolio.json`, next to the program, and reload it at startup.
- Start with three examples: IAM (Maroc Telecom), ATW (Attijariwafa Bank) and BCP (Banque Centrale Populaire), with shares and prices at 0.

Prices are entered by hand. Fees, taxes and dividends are not included. A stock with missing shares or prices is listed but left out of the totals.

## How to run

Python 3 is required, with no other packages.

```
python3 portfolio.py
```

## Example session

The prices below are made up for illustration. On first launch, choose `1` to enter your shares and buy price for a stock, then `2` to enter its current price.

```
Choice: 1

Add a stock (press Enter to cancel)
Ticker: IAM
Number of shares: 10
Buy price per share (MAD): 100
IAM saved.
Use option 2 to enter its current price.

Choice: 2

Update a current price (press Enter to cancel)
Stocks: IAM, ATW, BCP
Ticker: IAM
Current price per share (MAD): 95
IAM price updated.
```

After doing the same for ATW (5 shares bought at 500, current price 540), choose `5`:

```
Choice: 5

Sorted by gain/loss (MAD)
-----------------------------------------------------------------------------------
Ticker       Shares         Buy     Current          Value      Gain/Loss   Percent
-----------------------------------------------------------------------------------
ATW               5      500.00      540.00       2,700.00        +200.00    +8.00%
IAM              10      100.00       95.00         950.00         -50.00    -5.00%
BCP               0        0.00        0.00              -              -         -
-----------------------------------------------------------------------------------
Total portfolio value : 3,650.00 MAD
Total gain/loss       : +150.00 MAD (+4.29%)
Not counted in totals (missing shares or price): BCP
```
