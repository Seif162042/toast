import random
from collections import deque
import heapq
from planning.planning_problem import Planning_Problem 

class Planner():
    """
        Planner class with different planning method implementations
    """

    @classmethod
    def random_search(cls, start_state):
        """
            Implementation of random search.

            returns (path, step_count) where path is a list of actions to the goal and step_count is the number of states extended
        """

        open_list = [(start_state,[])] # this is a list of state,path. The path of the start state is empty.
        start_state["path"]  = [] # small hack: we add paths to the state in order to remember the path we travelled.
        step_count = 0
        
        while len(open_list) > 0:
            state, path = random.choice(open_list)
            step_count+= 1

            for action in Planning_Problem.actions:
                next_state = Planning_Problem.state_transition(state,action)
                next_path = path + [action]

                if Planning_Problem.goal(next_state):
                    return next_path, step_count
                else:
                    open_list.append((next_state,next_path))

        return None, step_count
    

    @classmethod
    def breadth_first_search(cls, start_state):
        """
            Implementation of Breadth First Search

            BFS explores states level by level, guaranteeing the shortest path
            in terms of number of actions (not time cost).

            returns (path, step_count) where path is a list of actions to the goal and step_count is the number of states extended
        """
        step_count = 0
        
        # Use a queue (FIFO) for BFS
        # Each element is (state, path_to_reach_state)
        queue = deque([(start_state, [])])
        
        # Track visited states to avoid cycles
        # We need to convert state dict to a hashable format for the visited set
        visited = set()
        visited.add(cls._state_to_tuple(start_state))
        
        while queue:
            # Pop from front of queue (FIFO - breadth first)
            state, path = queue.popleft()
            step_count += 1
            
            # Try all possible actions from current state
            for action in Planning_Problem.actions:
                next_state = Planning_Problem.state_transition(state, action)
                next_path = path + [action]
                
                # Check if we reached the goal
                if Planning_Problem.goal(next_state):
                    return next_path, step_count
                
                # Only add to queue if we haven't visited this state before
                state_tuple = cls._state_to_tuple(next_state)
                if state_tuple not in visited:
                    visited.add(state_tuple)
                    queue.append((next_state, next_path))
        
        # No path found
        return None, step_count
    

    @classmethod
    def shortest_toast_time_search(cls, start_state):
        """
            Implementation of a search algorithm that optimizes for the time it takes to toast a slice of bread.
            This time is measured within the state in attribute ["time"]
            
            Uses Uniform Cost Search (similar to Dijkstra's algorithm) where the cost is the time taken.
            This guarantees finding the path with minimum time cost.

            returns (path, step_count) where path is a list of actions to the goal and step_count is the number of states extended
        """
        step_count = 0
        counter = 0  # Counter to break ties in heap (avoids comparing states)
        
        # Priority queue: (time_cost, counter, state, path)
        # heapq will automatically sort by time_cost, then counter (never compares states)
        heap = [(0, counter, start_state, [])]
        counter += 1
        
        # Track visited states with their best known time cost
        # Key: state_tuple, Value: best time cost to reach this state
        visited = {}
        
        while heap:
            # Get state with lowest time cost
            current_time, _, state, path = heapq.heappop(heap)
            step_count += 1
            
            # Convert state to tuple for hashing
            state_tuple = cls._state_to_tuple(state)
            
            # Skip if we've already found a better path to this state
            if state_tuple in visited and visited[state_tuple] < current_time:
                continue
            
            # Mark this state as visited with this time cost
            visited[state_tuple] = current_time
            
            # Check if we reached the goal
            if Planning_Problem.goal(state):
                return path, step_count
            
            # Explore all possible actions
            for action in Planning_Problem.actions:
                next_state = Planning_Problem.state_transition(state, action)
                next_time = next_state["time"]
                next_path = path + [action]
                next_tuple = cls._state_to_tuple(next_state)
                
                # Only add to heap if we haven't visited or found a better path
                if next_tuple not in visited or visited[next_tuple] > next_time:
                    heapq.heappush(heap, (next_time, counter, next_state, next_path))
                    counter += 1
        
        # No path found
        return None, step_count
    
    
    @classmethod
    def _state_to_tuple(cls, state):
        """
            Helper function to convert a state dictionary to a hashable tuple.
            This is needed for the visited set.
            
            We exclude 'time' from the tuple since we want to track states
            by their configuration, not by when we reached them.
        """
        return (
            state["toaster_has_power"],
            state["toaster_is_on"],
            state["bread_location"],
            state["bread_state"]
        )
