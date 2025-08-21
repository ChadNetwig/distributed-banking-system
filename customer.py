"""
NAME      : Chad Netwig
DATE      : Nov 18, 2024
FILENAME  : customer.py
PROJECT 2 : Logical Clock

------------
DESCRIPTION:
------------
gRPC PROJECT:

This implements the Customer class for the distributed banking system project using gRPC.

The Customer class is used in "client.py" to create customer processes that interact with branch processes via gRPC.
Each customer is assigned a unique ID and a list of events passed in from the client.py that parsed the input.json file
for operations the customer process is to perform like deposit, withdraw, or query. The customer interacts with a branch
process that has the same ID as the customer, with the HTTP port for the branch being hardcoded as 5000 + customer ID.

The Customer class implements two main methods:

    - "createStub": Establishes a gRPC channel and stub for communication with the branch process at the HTTP port
      associated with the customer ID.

    - "executeEvents": Iterates through the list of events, sending requests to the branch process via gRPC based on the
      event type (deposit or withdraw). Logs the response as "success", "fail", or "error" to the recvMsg list.

-----------------------------------------------------
LOGICAL CLOCK PROJECT IMPLEMENTATION UPDATES TO CODE:
-----------------------------------------------------

- Added a "logical_clock" attriute to track the customer's logical clock for Lamport's logical clock algorithm
- Incremented the clock before sending each request
- Updated the "executeEvents" method to inclue 'customer-request-id' for each event as per the new input.json format
- NOTE: Updating the loical clock upon receiving a response is not required for Project 2

Comments throughout are prepended with "CLN:" to explain the Customer class implementation.

Comments throughout are prepended with "CLN P2:" to explain updates related to Lamport's logical clock implementation.
"""

import grpc
import banks_pb2
import banks_pb2_grpc
# import time

# CLN: Set DEBUG to True for detailed output during execution
DEBUG = True

if DEBUG:
    print("DEBUGGING ON for customer.py")

# CLN: Define a constant for the base port number
PORT_CONST = 5000


class Customer:
    def __init__(self, id, customer_requests):
        # CLN: Initialize the customer's ID and list of events (requests)
        self.id = id
        self.events = customer_requests

        # CLN: List to store received messages for debugging
        self.recvMsg = list()

        # CLN: Stub for communicating with the branch via gRPC
        self.stub = None

        # CLN P2: Initialize the logical clock for Lamport's algorithm
        self.logical_clock = 0

    def createStub(self):
        # CLN: Establish a gRPC channel to communicate with the branch server at the port 5000 + customer ID
        branch_port = 5000 + self.id  # CLN: Hardcoded port mapping
        channel = grpc.insecure_channel(f'localhost:{branch_port}')

        # CLN: Create the Customer stub for interacting with the BranchService gRPC service
        self.stub = banks_pb2_grpc.BranchServiceStub(channel)

        if DEBUG:
            print(f"DEBUG: Created Customer stub for BranchService on port {branch_port}")

    # CLN P2: Function to increment the logical clock before sending requests
    def increment_clock(self):
        self.logical_clock += 1

    # CLN P2: Function to update the logical clock based on received clock value
    def update_clock(self, received_clock):
        self.logical_clock = max(self.logical_clock, received_clock) + 1
        if DEBUG:
            print(f"DEBUG: Updated logical clock to {self.logical_clock} after receiving clock {received_clock}")

    def executeEvents(self):
        # CLN: Loop through each event in the list of events assigned to this customer
        for event in self.events:
            event_id = event['customer-request-id']  # CLN P2: Access 'customer-request-id' from input.json

            # CLN P2: Increment the logical clock for each event before sending a request
            self.increment_clock()

            try:
                # CLN P2: hndle 'deposit' event
                if event['interface'] == 'deposit':
                    # CLN P2: Create a DepositRequest message with logical clock and specified amount
                    request = banks_pb2.Request(
                        logical_clock=banks_pb2.LogicalClock(clock=self.logical_clock),
                        deposit=banks_pb2.DepositRequest(money=event['money'])
                    )
                    # CLN: Send the deposit request to the branch via gRPC and wait for response
                    response = self.stub.MsgDelivery(request, timeout=5)

                    # CLN: Log the response to recvMsg list for debugging
                    self.recvMsg.append({
                        "customer-request-id": event_id,
                        "interface": "deposit",
                        "result": response.deposit_response.result,
                        "logical_clock": self.logical_clock
                    })

                # CLN: handle 'withdraw' event
                elif event['interface'] == 'withdraw':
                    # CLN P2: Create a WithdrawRequest message with logical clock and specified amount
                    request = banks_pb2.Request(
                        logical_clock=banks_pb2.LogicalClock(clock=self.logical_clock),
                        withdraw=banks_pb2.WithdrawRequest(money=event['money'])
                    )
                    # CLN: Send the withdrawal request to the branch via gRPC and wait for response
                    response = self.stub.MsgDelivery(request, timeout=5)

                    # CLN P2: Log the response to recvMsg list for debugging
                    self.recvMsg.append({
                        "customer-request-id": event_id,
                        "interface": "withdraw",
                        "result": response.withdraw_response.result,
                        "logical_clock": self.logical_clock
                    })

            # CLN P2: Handle any gRPC errors during communication
            except grpc.RpcError as e:
                print(f"ERROR: Customer {self.id} request {event_id} failed with error: {e}")
                self.recvMsg.append({
                    "customer-request-id": event_id,
                    "interface": event['interface'],
                    "result": "error",
                    "logical_clock": self.logical_clock
                })
