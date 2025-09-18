from random import randint, choice
from BoardClasses import Move
from BoardClasses import Board
from copy import deepcopy
import math

#The following part should be completed by students.
#Students can modify anything except the class name and exisiting functions and varibles.
class StudentAI():

    def __init__(self,col,row,p):
        self.col = col
        self.row = row
        self.p = p
        self.board = Board(col,row,p)
        self.board.initialize_game()
        self.color = ''
        self.opponent = {1:2,2:1}
        self.color = 2
        
        
    def get_move(self,move):
        if len(move) != 0:
            self.board.make_move(move,self.opponent[self.color])
        else:
            self.color = 1
        moves = self.board.get_all_possible_moves(self.color)
        if len(moves) == 1 and len(moves[0]) == 1:
            selected_move = moves[0][0]
            self.board.make_move(selected_move, self.color)
            return selected_move

        tree = TreeNode(deepcopy(self.board), None, self.color) #create the node object
        best_move = self.run_mcts(tree) #run mct algorithm to get teh best move
        self.board.make_move(best_move, self.color) #make the best move
        return best_move

    
    def run_mcts(self, root): #runs the mct algorithm
        self.search_depth = 100 #amount of times iterated
        
        for _ in range(self.search_depth):
            current_node = self.select(root) #chooses the root node as  the current node
            if not current_node.is_terminal(): #checks if it is not a terminal node
                current_node = self.expand(current_node) #expands the current node
            outcome = self.simulate(current_node) #simulates the node and returns it in outcome
            self.backpropagate(current_node, outcome) #back propagates based on it
        
        optimal_child = max(root.children, key=lambda node: node.visits) #takes the max of all visited nodes
        return optimal_child.move #returns the most optimal move

    def select(self, node):
        while node.children: #while the current node still has children
            if not node.check_if_fully_expanded() or node.is_terminal(): #check if either the node is expanded or terminal
                break #get ouf of the loop
            node = max(node.children, key=lambda child: child.ucb_score()) #if it isnt then take the max of the scores and store it in node
        return node #return the selected/most optimal node

    def expand(self, node): #expands the current node
    #loops through all possible moves for the player
        for i, row in enumerate(node.board.get_all_possible_moves(node.player)):
            for j, move in enumerate(row): #loops through other set of moves
                if (i, j) in node.tried_moves: #if the move is already tried skip to next iteration
                    continue
                
                node.tried_moves.add((i, j)) #add into tried moves
                new_board = deepcopy(node.board) #makes a new copy of the board
                new_board.make_move(move, node.player) #makes a move on the new copy
                child_node = TreeNode(new_board, move, self.opponent[node.player], node) #creates a new node for new move
                node.children.append(child_node) #append it to the current node's child
                return child_node #return the child node
        
        return node #returns the current node
    

    def simulate(self, node): #simulates a game
        board_copy = deepcopy(node.board) #create a deepcopy of the current board
        current_player = node.player #get the player
        max_depth = 50  #set the maximum depth

        for _ in range(max_depth):
            winner = board_copy.is_win(self.opponent[current_player])

            if winner > 0:
                return 1 if winner == self.color else 0 #returns if win

            available_moves = board_copy.get_all_possible_moves(current_player) #get availiable moves
            if not available_moves: #if there are no availiable moves break out of the loop
                break

            selected_move = choice(choice(available_moves)) #select move with choice function
            board_copy.make_move(selected_move, current_player) #make the optimal move in simulation
            current_player = self.opponent[current_player] #make the opponent the current player

        return 1  

    def backpropagate(self, node, result): #propagates back to prev node
        while node:
            node.visits += 1
            node.wins += result
            node = node.parent
            
class TreeNode():
    def __init__(self, board, move, player, parent = None):
        self.board = board #current state of the board
        self.parent = parent #parent of the node
        self.move = move 
        self.player = player
        self.children = [] #list to store node's children
        self.visits = 0 #amount times node is visited
        self.color = 2 #color for expand
        self.tried_moves = set() #attempted moves
        self.wins = 0 #amount of wins


    def expand(self):
        move = self.move.pop()
        new_board = deepcopy(self.state)
        new_board.make_move(move, self.color)
        child_node = Node(self.state, new_board)
        self.children.append(child_node)
        return child_node


    def check_if_fully_expanded(self): 
        total_moves = self.board.get_all_possible_moves(self.player) #gets the total moves
        return len(self.children) >= sum(len(m) for m in total_moves) #returns bool indicating full expansion


    def pick_best_move(self, c=1.4): #selects the best move based on score
        best_node = None
        best_score = float('-inf')

    def is_terminal(self): #checks if the node is a terminal node
        return (self.board.is_win(self.player) != 0 or 
                not self.board.get_all_possible_moves(self.player))
        
    def ucb_score(self, c=1.4): #calculates the ucb score
        if self.visits == 0: #if there are no visits then return infinity
            return float('inf')

        avg_value = self.wins / self.visits #gets the average value
        exploration = c * math.sqrt(math.log(self.parent.visits + 1) / (self.visits)) #calculates exploration
        return avg_value + exploration #returns the calculated score

    


