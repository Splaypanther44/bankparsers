from pathlib import Path
import datetime
import pdfplumber
import pandas as pd
import re

current_dir = Path(".")
pdf_files = list(current_dir.glob("*.pdf"))
pdf_files.sort()

transactions = []

transaction_pattern = re.compile(
    r"(\d{2}/\d{2})\s+(.*?)\s+(-?(?:\d{1,3}(?:,\d{3})*|\d+)\.\d{2})$"
)

for pdfcase in pdf_files:
	current_section = "payments"

	with pdfplumber.open(pdfcase) as pdf:
		for page in pdf.pages:
			text = page.extract_text() or ""
			
			for line in text.splitlines():
				line_normalized = " ".join(line.lower().split()) 
				
				if "totaldeposits,creditsandinterest" in line_normalized:
					break
				
				if "totalotherwithdrawals,debitsandservicecharges" in line_normalized:
					current_section = "credits"
					continue
				
				match = transaction_pattern.search(line)
				
				if not match:
					continue
				
				date, payee, amount = match.groups()
				
				amount = float(amount.replace(",", ""))
				
				if current_section == "payments":
					amount = -amount
				
				date = date+"/"+datetime.date.today().strftime("%Y")
				
				transactions.append({
					"Date": date,
					"Payee": payee.strip(),
					"Amount": amount
				})	

df = pd.DataFrame(transactions)

df.to_csv("actual_import.csv", index=False)

print(f"Exported {len(df)} transactions")
