def walk_forward_window_sensitivity(strategies, data, windows):
    results = {}
    for w in windows:
        folds = []
        for i in range(0, len(data) - w, w // 2):
            train = data[i:i+w]
            test = data[i+w:i+2*w] if i+2*w <= len(data) else data[i+w:]
            if not test:
                continue
            for s in strategies:
                score = s(train, test)
                folds.append((w, score))
        results[w] = folds
    return results

if __name__ == "__main__":
    print("walk-forward window sensitivity ready")
