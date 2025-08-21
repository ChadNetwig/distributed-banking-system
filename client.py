"""
NAME      : Chad Netwig
DATE      : Nov 18, 2024
FILENAME  : client.py
PROJECT 2 : Logical Clock

------------
DESCRIPTION:
------------
gRPC PROJECT:

This is the client.py file for the distributed banking system project that uses gRPC for IPC.

This Python script initializes Customer instances from the passed in "input.json" file and sequentially sends
requests for deposit, withdrawal, and balance queries to branch server processes via gRPC. It collects and
formats the responses for each customer in the "output.json" file as specified by the project requirements.

-----------------------------------------------------
LOGICAL CLOCK PROJECT IMPLEMENTATION UPDATES TO CODE:
-----------------------------------------------------

- Implemented the creation of multiple customrs based on the new input.json for Project 2
- Implemented running each customer in parallel using threads to simulate conurrent customer operations for Proj 2.
- Ensured that customers send their events 'deposit' and 'withdraw' to branches with the logical clock embedded
  in the requests.

Comments throughout prepended with "CLN:" to explain the client.py implementation for this project.

Comments throughout prepended with "CLN P2:" to explain the Lamport's logical clock algorithm implementation for Proj 2.
"""

# CLN: Import necessary libraries and modules
import json
from customer import Customer  # CLN: Import the Customer class to handle customer processes
# from branch import Branch
import banks_pb2
import banks_pb2_grpc
import grpc
import threading
import time

# CLN: Set DEBUG to True for detailed debugging information
DEBUG = True

if DEBUG:
    print("DEBUGGING ON for client.py")

# CLN: Global lists to store outputs for all customers, branches, and events
customer_outputs = []
branch_outputs = []
all_events = []

# CLN P2: lock to prevent thread race conditions when appending to shaed lists
lock = threading.Lock()

# CLN P2: dict to store branch instances and gRPC stubs
branch_instances = {}
branch_stubs = {}


def run_customer(data):
    # CLN P2: func to run a single customer process."""
    if data["type"] == "customer":
        # CLN: Initialize a Customer object with the customer requests from input.json
        customer = Customer(data['id'], data['customer-requests'])
        customer.createStub()
        customer.executeEvents()

        # CLN P2: use a lock to prevnt premature data overwrites when appending customer outputs
        with lock:
            customer_events_list = []
            for event in customer.recvMsg:
                # CLN P2: prepare an ordered event for customer output
                ordered_event = {
                    "customer-request-id": event["customer-request-id"],
                    "logical_clock": event["logical_clock"],
                    "interface": event["interface"],
                    "comment": f"event_sent from customer {customer.id}"
                }
                customer_events_list.append(ordered_event)

                # CLN P2: add event to the global list if not already present to avoid dupes
                if ordered_event not in all_events:
                    all_events.append({
                        "id": customer.id,
                        "customer-request-id": event["customer-request-id"],
                        "type": "customer",
                        "logical_clock": event["logical_clock"],
                        "interface": event["interface"],
                        "comment": f"event_sent from customer {customer.id}"
                    })
                    if DEBUG:
                        print(f"[DEBUG] Added customer event: {all_events[-1]}")

            customer_outputs.append({
                "id": customer.id,
                "type": "customer",
                "events": customer_events_list
            })

            if DEBUG:
                print(f"[DEBUG] Customer {customer.id} events aggregated.")


def create_branch_stub(branch_id):
    # CLN P2: create and store a gRPC stub for a branch if it doesn't already exist
    with lock:  # CLN: Ensure thread safety when creating stubs
        if branch_id not in branch_stubs:
            branch_port = 5000 + branch_id
            address = f'localhost:{branch_port}'
            try:
                # CLN: Establish gRPC channel and create a stub for the branch
                channel = grpc.insecure_channel(address)
                stub = banks_pb2_grpc.BranchServiceStub(channel)
                branch_stubs[branch_id] = stub
                if DEBUG:
                    print(f"DEBUG: Created BranchService stub for branch ID {branch_id} on port {branch_port}")
            except Exception as e:
                print(f"ERROR: Failed to create stub for branch {branch_id} at {address}: {e}")


def fetch_final_branch_events(branch_data):
    # CLN P2: Fetch final events from branches usig grpc
    for branch_info in branch_data:
        if branch_info["type"] == "branch":
            branch_id = branch_info['id']
            create_branch_stub(branch_id)

            stub = branch_stubs.get(branch_id)
            if not stub:
                print(f"ERROR: Stub not found for branch {branch_id}")
                continue

            try:
                # CLN P2: fetch events from the branch using the "GetEvents" RPC
                response = stub.GetEvents(banks_pb2.Empty())
                branch_events = []

                with lock:
                    for event in response.events:
                        event_dict = {
                            "customer-request-id": event.customer_request_id,
                            "logical_clock": event.logical_clock,
                            "interface": event.interface,
                            "comment": event.comment
                        }
                        # CLN P2: avoid dupes events by checking if already logged
                        if event_dict not in all_events:
                            branch_events.append(event_dict)
                            all_events.append({
                                "id": branch_id,
                                "customer-request-id": event.customer_request_id,
                                "type": "branch",
                                "logical_clock": event.logical_clock,
                                "interface": event.interface,
                                "comment": event.comment
                            })

                    branch_outputs.append({
                        "id": branch_id,
                        "type": "branch",
                        "events": branch_events
                    })

                    if DEBUG:
                        print(f"[DEBUG] Final fetch for branch {branch_id} - Events: {branch_events}")

            except grpc.RpcError as e:
                print(f"ERROR: Failed to fetch events from branch {branch_id}: {e}")


def main():
    # CLN P2: main function to load input.json, run customer processes, and fetch branch evenst
    with open("input.json", "r") as f:
        customer_data = json.load(f)

    customer_threads = []

    # CLN P2: start threads for customers and initialize branch stubs
    for data in customer_data:
        if data["type"] == "customer":
            thread = threading.Thread(target=run_customer, args=(data,))
            customer_threads.append(thread)
            thread.start()
        elif data["type"] == "branch":
            create_branch_stub(data['id'])

    # # CLN P2: wait for all customer threads to finish
    for thread in customer_threads:
        thread.join()

    time.sleep(1)  # CLN P2:  delay to ensure all branch events are propagated

    # CLN P2: fetch final branch events using gRPC
    fetch_final_branch_events(customer_data)

    print("[DEBUG] All customer and branch threads completed execution")

    # CLN P2: sort all events by logical clock and customer-request-id
    sorted_all_events = sorted(all_events, key=lambda x: (x["logical_clock"], x["customer-request-id"]))

    output_data = []
    output_data.extend(sorted(customer_outputs, key=lambda x: x["id"]))
    output_data.extend(sorted(branch_outputs, key=lambda x: x["id"]))
    output_data.extend(sorted_all_events)

    if DEBUG:
        print("[DEBUG] Final output data:")
        print(json.dumps(output_data, indent=2))

    # CLN: write to output.json
    with open("output.json", "w") as outfile:
        json.dump(output_data, outfile, indent=2)
        print("[DEBUG] Saved output to output.json")


if __name__ == "__main__":
    main()
