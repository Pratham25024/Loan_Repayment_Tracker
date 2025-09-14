# Loan Repayment Tracker

borrowed_amount = float(input("Enter the borrowed amount: "))
remaining = borrowed_amount
transactions = []

while remaining > 0:
    repayment = float(input("Enter repayment amount: "))
    
    if repayment <= 0:
        print("⚠️ Repayment must be greater than 0.")
        continue
    
    if repayment > remaining:
        print(f"⚠️ You entered {repayment}, but only {remaining} is left.")
        continue
    
    # Deduct repayment
    remaining -= repayment
    transactions.append(repayment)
    
    print(f"✅ Paid {repayment}. Remaining balance: {remaining}")
    
    # Stop if fully repaid
    if remaining == 0:
        print("\n🎉 Loan fully repaid! Congratulations!")
        break

# Show transaction history
print("\n📌 Transaction History:")
for i, amt in enumerate(transactions, start=1):
    print(f"Day {i}: Paid {amt} | Remaining: {borrowed_amount - sum(transactions[:i])}")
print(f"\nTotal Paid: {sum(transactions)} | Final Remaining: {remaining}")
