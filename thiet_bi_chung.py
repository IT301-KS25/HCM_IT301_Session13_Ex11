"""Phát hiện nhiều tài khoản khách hàng Xanh SM dùng chung một thiết bị (dấu hiệu lạm dụng khuyến mãi)."""


def normalize(text):
    return text.strip().upper()


def shared_devices(logins, limit):
    """Dict thiết bị -> list tài khoản khác nhau (thứ tự gặp lần đầu), chỉ gồm thiết bị có ít nhất limit tài khoản."""
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")

    seen_pairs = set()  # tra cặp (tài khoản, thiết bị) trung bình O(1)
    accounts_of = {}
    for account, device in logins:
        account = normalize(account)
        device = normalize(device)
        accounts_of.setdefault(device, [])
        pair = (account, device)
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            accounts_of[device].append(account)

    result = {}
    for device, accounts in accounts_of.items():
        if len(accounts) >= limit:
            result[device] = accounts
    return result


def suspicious_accounts(logins, limit):
    """List tài khoản (không trùng, thứ tự gặp lần đầu trong kết quả shared_devices) cần khóa khuyến mãi."""
    seen = set()
    result = []
    for accounts in shared_devices(logins, limit).values():
        for account in accounts:
            if account not in seen:
                seen.add(account)
                result.append(account)
    return result


def alert_lines(logins, limit):
    """Các dòng cảnh báo gửi nhóm chống gian lận."""
    devices = shared_devices(logins, limit)
    if not devices:
        return ["Không có thiết bị đáng ngờ"]

    lines = []
    for device, accounts in devices.items():
        lines.append(f"Thiết bị {device}: {len(accounts)} tài khoản ({', '.join(accounts)})")
    return lines


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)