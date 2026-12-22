import concurrent.futures
import time

def enrich_classifier(source):
    """Enrich classifier data from a source."""
    # Simulate I/O-bound operation
    time.sleep(3)
    return f"Enriched {source}"

def batch_ssh_bans(bans):
    """Batch SSH bans using nftables."""
    # Simulate batch SSH ban application
    time.sleep(2)
    return "Banned"

def classify_and_ban(events):
    """Classify events and batch ban SSH hosts."""
    start_time = time.time()
    
    enriched_events = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        future_to_source = {executor.submit(enrich_classifier, event['source']): event for event in events}
        for future in concurrent.futures.as_completed(future_to_source):
            enriched_event = future.result()
            enriched_events.append(enriched_event)
    
    bans = [{'host': event['host'], 'ban': True} for event in enriched_events]
    result = batch_ssh_bans(bans)
    
    end_time = time.time()
    print(f"Classification and ban took {end_time - start_time:.2f}s")
    return result

