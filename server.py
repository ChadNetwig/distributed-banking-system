"""
NAME      : Chad Netwig
DATE      : Nov 17, 2024
FILENAME  : server.py
PROJECT 2 : Logical Clock

------------
DESCRIPTION:
------------
gRPC PROJECT:

This is the server.py file for the distributed banking system project that uses gRPC for IPC

This Python script initializes and launches multiple branch servers in the distributed banking system based on the
the input from the "input.json" file. A gRPC server process for each branch is initilized and assigned a unique branch
ID based on the PORT_CONST and branch ID, which listens in on that HTTP port for IPC with branches and customer
processes. Uses multiprocessing to launch the branch processes on the separate HTTP ports.

The branches are responsible for maintaining a synchronized balance and handling requests for
deposit, withdraw, and balance query operations.

Comments throughout prepended with "CLN:" to explain the server.py implementation for this project.

"""

import grpc
import banks_pb2_grpc
from branch import Branch
import json
from concurrent import futures
from multiprocessing import Process

# CLN: define a constant for the base port number
PORT_CONST = 5000


# CLN: creates an instance of the imported Branch class with the appropriate branch ID, balance, and list of branches
# and the server (process) is started on the given HTTP port to listen for gRPC IPC requests
def serve(branch_id, balance, branches):
    # CLN: initialize the gRPC server with a single threaded executor to allow sequential processing
    #server = grpc.server(futures.ThreadPoolExecutor(max_workers=1))

    # CLN P2: increased max_workers to handle more concurrent requests
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=5))

    # CLN: create a Branch instance with the specified ID, balance, and list of branches
    branch = Branch(branch_id, balance, branches)

    # CLN: add the Branch service to the server to handle incoming requests
    banks_pb2_grpc.add_BranchServiceServicer_to_server(branch, server)

    # CLN: bind the server to a unique port based on branch ID
    server.add_insecure_port(f'[::]:{PORT_CONST + branch_id}')

    # CLN: start the gRPC server
    server.start()

    # CLN: wait for the server to run indefinitely until ctrl-c to terminate
    server.wait_for_termination()


def main():
    # CLN: load branch configuration from input.json file
    with open("input.json", "r") as f:
        config = json.load(f)

    # CLN: list to store all process objects for branch servers
    processes = []

    # CLN: iterate through each branch configuration and start a server instance
    for branch_config in config:
        if branch_config["type"] == "branch":
            branch_id = branch_config["id"]
            balance = branch_config["balance"]

            # CLN: extract the list of branch IDs to establish network connections
            branches = [b["id"] for b in config if b["type"] == "branch"]

            # CLN: start a gRPC server for each branch with the specified configuration
            process = Process(target=serve, args=(branch_id, balance, branches))
            process.start()
            processes.append(process)

    # CLN: Keep the main server process running by waiting for all branch server processes to complete.
    # The main process will only terminate when all branch server processes are stopped explicitly (ctrl-c)
    for process in processes:
        process.join()

if __name__ == "__main__":
    main()
