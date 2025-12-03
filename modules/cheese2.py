import chess
import chess.svg
import random
import time

class AutomotiveChessAgent:
    
    # Chess agent inspired by automotive AI decision-making systems.
    # 
    # Strategy Philosophy (Automotive AI Analogy):
    #  Sensor Fusion: Evaluates multiple board features ( cameras, radar, lidar)
    #  Risk Assessment: Prioritizes king safety ( collision avoidance)
    #  Path Planning: Controls center and piece development ( route optimization)
    #  Threat Detection: Identifies opponent threats ( obstacle detection)
    #  Adaptive Decision-Making: Balances offense/defense ( speed vs safety)
    
    
    def __init__(self, name="AutoChess"):
        self.name = name
        self.moves_analyzed = 0
        
    def evaluate_position(self, board):
        
        # Multi-sensor evaluation ( sensor fusion in autonomous vehicles).
        # Combines multiple metrics to assess board state.
                    
        score = 0
        
        # 1. MATERIAL ASSESSMENT (Primary Sensor -  vision system)
        piece_values = {
            chess.PAWN: 100,
            chess.KNIGHT: 320,
            chess.BISHOP: 330,
            chess.ROOK: 500,
            chess.QUEEN: 900,
            chess.KING: 20000
        }
        
        for square in chess.SQUARES:
            piece = board.piece_at(square)
            if piece:
                value = piece_values[piece.piece_type]
                if piece.color == chess.WHITE:
                    score += value
                else:
                    score -= value
        
        # 2. CENTER CONTROL (Path Planning - optimal route selection,)
        # score incentivises a particular course of action
        center_squares = [chess.E4, chess.E5, chess.D4, chess.D5]
        extended_center = [chess.C3, chess.C4, chess.C5, chess.C6,
                          chess.D3, chess.D6, chess.E3, chess.E6,
                          chess.F3, chess.F4, chess.F5, chess.F6]
        
        for square in center_squares:
            piece = board.piece_at(square)
            if piece:
                if piece.color == chess.WHITE:
                    score += 30
                else:
                    score -= 30
                    
        for square in extended_center:
            piece = board.piece_at(square)
            if piece:
                if piece.color == chess.WHITE:
                    score += 10
                else:
                    score -= 10
        
        # 3. KING SAFETY (Collision Avoidance - highest priority in autonomous driving)
        white_king_square = board.king(chess.WHITE)
        black_king_square = board.king(chess.BLACK)
        
        # Check if kings are castled (safe position)
        if white_king_square in [chess.G1, chess.C1]:
            score += 50
        if black_king_square in [chess.G8, chess.C8]:
            score -= 50
            
        # Penalize exposed kings
        white_king_attackers = len(board.attackers(chess.BLACK, white_king_square))
        black_king_attackers = len(board.attackers(chess.WHITE, black_king_square))
        score -= white_king_attackers * 50
        score += black_king_attackers * 50
        
        # 4. MOBILITY (Maneuverability -  vehicle degrees of freedom)
        score += len(list(board.legal_moves)) * 10 if board.turn == chess.WHITE else -len(list(board.legal_moves)) * 10
        
        # 5. PIECE DEVELOPMENT (Progressive Enhancement -  gradual acceleration)
        back_rank_pieces_white = sum(1 for sq in [chess.B1, chess.C1, chess.F1, chess.G1] 
                                     if board.piece_at(sq) and board.piece_at(sq).color == chess.WHITE)
        back_rank_pieces_black = sum(1 for sq in [chess.B8, chess.C8, chess.F8, chess.G8] 
                                     if board.piece_at(sq) and board.piece_at(sq).color == chess.BLACK)
        score -= back_rank_pieces_white * 15
        score += back_rank_pieces_black * 15
        
        return score if board.turn == chess.WHITE else -score
    
    def select_move(self, board):
        
        #Adaptive decision-making system ( autonomous vehicle navigation).
        #Evaluates all possible moves and selects the best one.
        
        legal_moves = list(board.legal_moves)
        
        if not legal_moves:
            return None
        
        # THREAT DETECTION: Prioritize capturing high-value pieces
        capture_moves = []
        for move in legal_moves:
            if board.is_capture(move):
                captured_piece = board.piece_at(move.to_square)
                if captured_piece:
                    capture_moves.append(move)
        
        # EMERGENCY RESPONSE: If in check, prioritize getting out of check
        if board.is_check():
            best_move = None
            best_score = float('-inf')
            
            for move in legal_moves:
                board.push(move)
                score = self.evaluate_position(board)
                board.pop()
                
                if score > best_score:
                    best_score = score
                    best_move = move
                    
            self.moves_analyzed += len(legal_moves)
            return best_move
        
        # STRATEGIC PLANNING: Look ahead 1-2 moves ( predictive path planning)
        best_move = None
        best_score = float('-inf')
        
        for move in legal_moves:
            board.push(move)
            
            # Simple minimax: assume opponent makes best response
            opponent_best_score = float('inf')
            for opponent_move in list(board.legal_moves)[:10]:  # Limit search for performance
                board.push(opponent_move)
                score = self.evaluate_position(board)
                board.pop()
                
                if score < opponent_best_score:
                    opponent_best_score = score
            
            current_score = opponent_best_score
            board.pop()
            
            # Bonus for captures (aggressive obstacle removal)
            if move in capture_moves:
                current_score += 50
            
            if current_score > best_score:
                best_score = current_score
                best_move = move
        
        self.moves_analyzed += len(legal_moves)
        return best_move




def play_chess_game(player1_type="human", player2_type="ai", display_board=True):

    # Main game loop for chess with strategic AI agent.
    
    board = chess.Board()
    agent1 = AutomotiveChessAgent("WhiteAgent") if player1_type == "ai" else None
    agent2 = AutomotiveChessAgent("BlackAgent") if player2_type == "ai" else None
    
    move_count = 0
    move_history = []
    
    print("=" * 46)
    print("INTELLIGENT CHESS GAME - AUTOMOTIVE AI STRATEGY")
    print("=" * 46)
    print(f"\nWhite Player: {'AI Agent' if player1_type == 'ai' else 'Human'}")
    print(f"Black Player: {'AI Agent' if player2_type == 'ai' else 'Human'}")
    print("\nStrategy: Inspired by autonomous vehicle decision-making")
    print("- Multi-sensor evaluation (material, position, safety)")
    print("- Risk assessment (king safety priority)")
    print("- Path planning (center control)")
    print("- Threat detection (capture opportunities)")
    print("=" * 46)
    time.sleep(5)
    
    while not board.is_game_over():
        move_count += 1
        time.sleep(3)
        current_player = "White" if board.turn == chess.WHITE else "Black"
        
        print(f"\n{'='*46}")
        print(f"Move {move_count} - {current_player}'s Turn")
        print(f"{'='*46}")
        
        if display_board:
            print("\nCurrent Board:")
            print(board)
            print()
        
        # Determine if current player is AI or human
        if board.turn == chess.WHITE and player1_type == "ai":
            agent = agent1
        elif board.turn == chess.BLACK and player2_type == "ai":
            agent = agent2
        else:
            agent = None
        
        if agent:
            # AI move
            print(f"{agent.name} is analyzing position...")
            move = agent.select_move(board)
            
            if move:
                print(f"Selected Move: {move} (UCI: {move.uci()})")
                
                # Provide commentary
                if board.is_capture(move):
                    print("  → Tactical Capture (Threat Elimination)")
                if move.to_square in [chess.E4, chess.E5, chess.D4, chess.D5]:
                    print("  → Center Control (Optimal Positioning)")
                    
                move_history.append({
                    'move_num': move_count,
                    'player': current_player,
                    'move': move.uci(),
                    'type': 'AI'
                })
                
                board.push(move)
                time.sleep(0.5)  # Pause for readability
        else:
            # Human move
            print("Legal moves:", ", ".join([m.uci() for m in list(board.legal_moves)]))
            while True:
                try:
                    move_input = input("Enter your move (UCI notation, e.g., e2e4): ").strip()
                    move = chess.Move.from_uci(move_input)
                    if move in board.legal_moves:
                        move_history.append({
                            'move_num': move_count,
                            'player': current_player,
                            'move': move.uci(),
                            'type': 'Human'
                        })
                        board.push(move)
                        break
                    else:
                        print("Illegal move! Try again.")
                except Exception as e:
                    print(f"Invalid input: {e}. Try again.")
        
        # Check game status
        if board.is_check():
            print(f"\n  CHECK! {current_player}'s king is under threat!")
        
        print(f"\nMaterial Balance: {evaluate_material(board)}")
    
    # Game Over - Display Results
    print("\n" + "=" * 46)
    print("GAME OVER!")
    print("=" * 46)
    
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        print(f"\n CHECKMATE! {winner} wins!")
    elif board.is_stalemate():
        print("\n STALEMATE! Game is a draw.")
    elif board.is_insufficient_material():
        print("\n DRAW! Insufficient material to checkmate.")
    else:
        print("\n DRAW!")
    
    print(f"\nFinal Result: {board.result()}")
    print(f"\nTotal Moves: {move_count}")
    
    # Display move history
    print("\n" + "=" * 46)
    print("MOVE HISTORY")
    print("=" * 46)
    for record in move_history[-50:]:  # Show last 50 moves
        print(f"Move {record['move_num']}: {record['player']} ({record['type']}) - {record['move']}")
    
    # Performance statistics
    if agent1:
        print(f"\nWhite AI analyzed {agent1.moves_analyzed} total positions")
    if agent2:
        print(f"Black AI analyzed {agent2.moves_analyzed} total positions")
    
    print("\nFinal Board State:")
    print(board)
    
    return board


def evaluate_material(board):
    #Calculate material advantage.
    piece_values = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9
    }
    
    white_material = sum(piece_values.get(board.piece_at(sq).piece_type, 0) 
                        for sq in chess.SQUARES 
                        if board.piece_at(sq) and board.piece_at(sq).color == chess.WHITE)
    black_material = sum(piece_values.get(board.piece_at(sq).piece_type, 0) 
                        for sq in chess.SQUARES 
                        if board.piece_at(sq) and board.piece_at(sq).color == chess.BLACK)
    
    diff = white_material - black_material
    if diff > 0:
        return f"+{diff} (White ahead)"
    elif diff < 0:
        return f"{diff} (Black ahead)"
    else:
        return "Even"


# Run the game
if __name__ == "__main__":
    # AI vs AI game
    play_chess_game(player1_type="ai", player2_type="ai", display_board=True)
    
    # To play Human vs AI, use:
    # play_chess_game(player1_type="human", player2_type="ai", display_board=True)