# Storage St1 Storage Inventory Hf Usage W

<!-- drafted by the CIOS dev queue (job #1446, model tier mid); merged on green CI, reported -->
## STORAGE ST1: Storage Inventory + HF Usage Watcher

To manage and monitor storage effectively within CIOS, we need to maintain a detailed inventory of storage resources and set up alerts for high-frequency (HF) usage. This ensures that we stay within our allocated limits and avoid potential disruptions.

### Storage Inventory

We will track storage usage across different classes using the `df` and `du` commands. This will provide an overview of disk space utilization on servers and individual drives. Additionally, we will monitor the usage of the HF repository per class to ensure efficient resource allocation.

### HF Usage Watcher

To prevent any storage tier from hitting its 80% capacity limit, we will implement a monthly watcher that checks the current usage levels. If any tier approaches this threshold, an alert will be triggered. This allows us to proactively address potential issues before they become critical.

### Implementation Steps

1. **Inventory Documentation**: Create a document that dynamically generates the storage inventory based on real-time data from `df` and `du` commands.
2. **Alert System**: Develop a script that runs monthly to check storage usage. If any tier exceeds 80%, send an alert via email or notification system.
3. **Testing**: Regularly test the inventory document generation and alert functionality to ensure accuracy and reliability.

By following these steps, we can effectively manage storage resources and maintain optimal performance within CIOS.
