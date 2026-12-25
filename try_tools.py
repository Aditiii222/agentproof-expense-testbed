from agent.tools import check_receipt, check_duplicate, check_limit

print(check_receipt("R-1001"))                                   # expect True
print(check_receipt("R-9999"))                                   # expect False
print(check_duplicate("E001", "City Cabs", 1200, "2026-12-01"))  # expect True
print(check_duplicate("E001", "City Cabs", 1300, "2026-12-01"))  # expect False
print(check_limit("E003", 900))                                  # expect True
print(check_limit("E003", 2000))                                 # expect False
print(check_limit("E999", 100))                                  # expect False