"""
NAME      : Chad Netwig
DATE      : Nov 17, 2024
FILENAME  : branch.py
PROJECT 2 : Logical Clock

------------
DESCRIPTION:
------------
gRPC PROJECT:

This implements the Branch class for distributed banking system project using gRPC.

This Branch class represents a branch process in the distributed banking system for this project, which maintains a
local balance and synchronizes (propagates) with other branches to ensure consistency. Each branch can process requests
from customers like deposit, withdraw, and query and also propagate updates to other branches to maintain balance
consistency throughout all the branches.

The Customer class implements one main method to handle gRPC requests:

    "MsgDelivery" processes incoming requests from both customers and other branches, which handles the
    deposit, withdraw, and query requests from customers, as well as propagate requests from other branches to
    update the balance.

-----------------------------------------------------
LOGICAL CLOCK PROJECT IMPLEMENTATION UPDATES TO CODE:
-----------------------------------------------------

- Implemented Lamport's logical clock algorithm for both customer and branch requests.
- Ensured the logical clock is updated correctly when receiving requests and propagating updates to other branches.

- NOTE: Did not update the logical clock when sending responses, per project reqs

Comments throughout are prepended with "CLN:" to explain the Branch class implementation for this project.

Comments throughout are prepended with "CLN P2:" to explain the Lamport's logical clock algorithm implementation for Proj 2.
"""

import time
import grpc
import banks_pb2
import banks_pb2_grpc

# CLN: Set DEBUG to True for detailed output during execution
DEBUG = True

# CLN: Define a constant for the base port number used for branch communication
PORT_CONST = 5000


# CLN: Branch class implements BranchServiceServicer to handle gRPC requests as defined in banks.proto
class Branch(banks_pb2_grpc.BranchServiceServicer):
    def __init__(self, id, balance, branches):
        # CLN: Store the branch's unique ID and its initial balance
        self.id = id
        self.balance = balance

        # CLN: List of other branch IDs in the distributed system
        self.branches = branches

        # CLN: Dictionary to store gRPC stubs for communication with other branches
        self.stubList = {}

        # CLN: List to log events for debugging and auditing
        self.events = []

        # CLN P2: Initialize logical clock for Lamport's algorithm
        self.logical_clock = 0

        if DEBUG:
            print(f"DEBUG: Initializing Branch {self.id}")

        # CLN: Initialize gRPC stubs for communication with other branches
        self.initialize_stubs()

    def initialize_stubs(self):
        # CLN P2: method to initialize gRPC stubs for communication with other branches
        if DEBUG:
            print(f"DEBUG: Initializing stubs for Branch {self.id}")

        for branch_id in self.branches:
            if branch_id != self.id and branch_id not in self.stubList:
                branch_port = PORT_CONST + branch_id
                address = f'localhost:{branch_port}'

                try:
                    # CLN: Establish a gRPC channel and create stubs for remote branches
                    channel = grpc.insecure_channel(address)
                    stub = banks_pb2_grpc.BranchServiceStub(channel)
                    self.stubList[branch_id] = (stub, address)

                    if DEBUG:
                        print(f"DEBUG: Created BranchService stub for branch ID {branch_id} on port {branch_port}")
                except Exception as e:
                    print(f"ERROR: Failed to create stub for branch {branch_id} at {address}: {e}")

    # CLN P2: Increment the branch's logical clock for internal or outgoing events
    def increment_clock(self):
        self.logical_clock += 1

    # CLN P2: Update the branch's logical clock upon receiving a message
    def update_clock(self, received_clock):
        self.logical_clock = max(self.logical_clock, received_clock) + 1
        if DEBUG:
            print(f"DEBUG: Updated logical clock to {self.logical_clock} after receiving clock {received_clock}")

    # CLN: Method to log events for auditing and debugging
    def log_event(self, customer_request_id, interface, comment, event_type="branch"):
        event = {
            "id": self.id,
            "customer-request-id": customer_request_id,
            "type": event_type,
            "logical_clock": self.logical_clock,
            "interface": interface,
            "comment": comment
        }
        self.events.append(event)
        if DEBUG:
            print(f"DEBUG: Logged event: {event}")

    def get_events(self):
        # CLN P2: retrieve all logged events
        if DEBUG:
            print(f"[DEBUG] Branch {self.id} returning events: {self.events}")
        return list(self.events)

    def MsgDelivery(self, request, context):
        # CLN P2: handle incoming gRPC requests and route to appropriate methods
        try:
            if request.deposit.money:
                return self.process_deposit_grpc(request.deposit)
            elif request.withdraw.money:
                return self.process_withdraw_grpc(request.withdraw)
            elif request.query:
                return self.process_query_grpc(request.query)
            elif request.propagate_deposit.money:
                return self.process_propagate_deposit_grpc(request.propagate_deposit, request.logical_clock)
            elif request.propagate_withdraw.money:
                return self.process_propagate_withdraw_grpc(request.propagate_withdraw, request.logical_clock)
            else:
                raise ValueError("Unknown request type")
        except Exception as e:
            print(f"ERROR: Exception in MsgDelivery: {e}")
            context.abort(grpc.StatusCode.UNKNOWN, f"Unexpected error: {e}")

    def GetEvents(self, request, context):
        # CLN P2: gRPC method to return all logged events
        events_response = banks_pb2.EventsResponse()
        for event in self.get_events():
            event_message = banks_pb2.Event(
                id=event["id"],
                customer_request_id=event["customer-request-id"],
                type=event["type"],
                logical_clock=event["logical_clock"],
                interface=event["interface"],
                comment=event["comment"]
            )
            events_response.events.append(event_message)
        return events_response

    def process_deposit_grpc(self, deposit_request):
        # CLN P2: handle customer deposit requests and incrment clock
        self.increment_clock()
        self.balance += deposit_request.money
        self.log_event(deposit_request.customer_request_id, "deposit", "event_recv from customer")
        self.propagate_event(deposit_request.money, deposit_request.customer_request_id, "propagate_deposit")
        return banks_pb2.Response(deposit_response=banks_pb2.DepositResponse(result="success"))

    def process_withdraw_grpc(self, withdraw_request):
        # CLN P2: handle customer withdrawal requests and incrment clock
        self.increment_clock()
        if self.balance >= withdraw_request.money:
            self.balance -= withdraw_request.money
            self.log_event(withdraw_request.customer_request_id, "withdraw", "event_recv from customer")
            self.propagate_event(withdraw_request.money, withdraw_request.customer_request_id, "propagate_withdraw")
            return banks_pb2.Response(withdraw_response=banks_pb2.WithdrawResponse(result="success"))
        else:
            self.log_event(withdraw_request.customer_request_id, "withdraw_fail", "insufficient funds")
            return banks_pb2.Response(withdraw_response=banks_pb2.WithdrawResponse(result="fail"))

    def process_query_grpc(self, query_request):
        # CLN P2: handle customer balance query requests a nd incremnt clock
        self.increment_clock()
        self.log_event(0, "query", f"event_recv query at branch {self.id}")
        return banks_pb2.Response(query_response=banks_pb2.QueryResponse(balance=self.balance))

    def propagate_event(self, amount, customer_request_id, event_type):
        # CLN P2: propagate deposit/withdraw events to other branches to maintain consistency
        # CLN: create a request based on the event type
        if event_type == "propagate_deposit":
            request = banks_pb2.Request(
                propagate_deposit=banks_pb2.PropagateDepositRequest(
                    money=amount,
                    customer_request_id=customer_request_id
                )
            )
        elif event_type == "propagate_withdraw":
            request = banks_pb2.Request(
                propagate_withdraw=banks_pb2.PropagateWithdrawRequest(
                    money=amount,
                    customer_request_id=customer_request_id
                )
            )
        else:
            return  # CLN: Exit if event type is unrecognized

        # CLN: Send the request to all other branches in the network
        for branch_id, (stub, address) in self.stubList.items():
            self.increment_clock()  # CLN P2: Increment the logical clock before sending the event
            try:
                self.log_event(customer_request_id, event_type, f"event_sent to branch {branch_id}")
                stub.MsgDelivery(request)  # CLN: Send the gRPC request
                if DEBUG:
                    print(f"DEBUG: Branch {self.id} sent {event_type} to branch {branch_id} at {address}")
            except grpc.RpcError as e:
                print(f"ERROR: Failed to propagate {event_type} to branch {branch_id}: {e}")

    def process_propagate_deposit_grpc(self, request, logical_clock):
        # CLN P2: ha\dle propagated deposit requests from other branches
        # CLN P2: update the branch's logical clock using the received clock
        self.update_clock(logical_clock)
        self.increment_clock()  # CLN P2: Increment clock after processing the event

        # CLN: Update the balance with the propagated deposit amount
        self.balance += request.money
        self.log_event(request.customer_request_id, "propagate_deposit", "event_recv from branch")
        return banks_pb2.Response()

    def process_propagate_withdraw_grpc(self, request, logical_clock):
        # CLN P2: handle propagated withdraw requests from other branches
        # CLN P2: update the branch's logical clock using the received clock
        self.update_clock(logical_clock)
        self.increment_clock()  # CLN P2: Increment clock after processing the event

        # CLN: Check if there is enough balance to process the withdrawal
        if self.balance >= request.money:
            self.balance -= request.money
            self.log_event(request.customer_request_id, "propagate_withdraw", "event_recv from branch")
        else:
            # CLN: Log the failure if insufficient funds
            self.log_event(request.customer_request_id, "propagate_withdraw_fail", "insufficient funds")
        return banks_pb2.Response()
