def check_margin(util, cap):
    if util > cap:
        return "MARGIN_REJECTED"
    return "accepted"

