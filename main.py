import pygame

# 1. เริ่มต้นระบบ
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()
running = True

ROWS, COLS = 8, 8
CELL_SIZE = 60
BOARD_WIDTH = COLS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE
OFFSET_X = (SCREEN_WIDTH - BOARD_WIDTH) // 2
OFFSET_Y = (SCREEN_HEIGHT - BOARD_HEIGHT) // 2

class BoardCell:
    def __init__(self, screen, row, col, size, active):
        self.screen = screen
        # เก็บตำแหน่ง row, col ไว้คำนวณพิกัดจริงตอนวาด
        self.row = row
        self.col = col
        self.size = size
        self.active = active
        self.activeColor = "#769556"
        self.nonActiveColor = "#EEEED2"
        x = (self.col * self.size) + OFFSET_X
        y = (self.row * self.size) + OFFSET_Y
        self.pos = (x, y)
        self.side = True
        self.isKingArea = False

    def show(self):
            # พิกัดจริง = (ตำแหน่งช่อง * ขนาดช่อง) + ระยะห่างจากขอบ
            color = self.activeColor if self.active else self.nonActiveColor
            pygame.draw.rect(self.screen, color, (self.pos[0], self.pos[1], self.size, self.size))
            # วาดเส้นขอบบางๆ ให้เห็นช่องชัดขึ้น (Optional)
            pygame.draw.rect(self.screen, "black", (self.pos[0], self.pos[1], self.size, self.size), 1)

    def cellCenter(self):
        cellPos = self.pos
        sizeCell = self.size
        centerX = cellPos[0] + (sizeCell/2)
        centerY = cellPos[1] + (sizeCell/2)

        return (centerX, centerY)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PIECE_WHITE = (240, 240, 240) # ขาวนวลๆ
PIECE_BLACK = (20, 20, 20)    # ดำเกือบสนิท

class CheckersPiece:
    def __init__(self, screen, row, col, color, colorKing):
        self.screen = screen
        self.row = row
        self.col = col
        self.color = color
        self.colorKing = colorKing
        self.radius = 20
        self.pos = ()
        self.side = True
        self.active = False
        self.isKing = False
        self.clicked = False
        self.isKing = False
        
    def show(self):

        if self.clicked:
            color = "green"
        elif self.isKing:
            color = self.colorKing
        else:
            color = self.color

        # 2. วาดขอบหมาก (สีตรงข้าม) เพื่อให้เห็นชัด
        outline_color = BLACK if color == PIECE_WHITE else WHITE
        pygame.draw.circle(self.screen, outline_color, (self.pos[0], self.pos[1]), self.radius)
        
        # 3. วาดตัวหมากจริง
        pygame.draw.circle(self.screen, color, (self.pos[0], self.pos[1]), self.radius - 2)
        
        # 4. ถ้าเป็นขุน ให้วาดสัญลักษณ์ (เช่น วงกลมเล็กๆ ตรงกลาง)
        if self.isKing:
            crown_color = (255, 215, 0) # สีทอง
            pygame.draw.circle(self.screen, crown_color, (self.pos[0], self.pos[1]), self.radius // 3)

    def move(self, row, col, center, turn):
        self.row = row
        self.col = col
        self.pos = center

        return not turn
        


myFont = pygame.font.SysFont("Arial", 20)

initBoard = [
    [0, 2, 0, 2, 0, 2, 0, 2],
    [2, 0, 2, 0, 2, 0, 2, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 0],
]
turn = True


cells = []
for row in range(ROWS):
    for col in range(COLS):
        #วาดกระดาน
        active = False if (row + col) % 2 == 0 else True
        cell = BoardCell(screen, row, col, CELL_SIZE, active)
        if row == 0 or row == 7:
            cell.isKingArea = True
        cells.append(cell)

pieces = []
for row in range(ROWS):
    for col in range(COLS):
        idxReverse = 8*row + col
        boardCell = cells[idxReverse]

        state = initBoard[row][col]
        if state:
            if state == 1:
                color = WHITE
                side = True
                colorKing = (255, 215, 0)
            elif state == 2:
                color = BLACK
                colorKing = (184, 134, 11)
                side = False
            piece = CheckersPiece(screen, row, col, color, colorKing)
            piece.pos = boardCell.cellCenter()
            piece.active = True
            piece.side = side
            boardCell.side = side
            pieces.append(piece)


def checkKillingTurn():
    res = []
    for piece in pieces:
        if piece.side == turn:
            res += isEnemiesToKill(piece)

    return res

def isEnemiesToKill(piece):
    res = []
    pieceRow = piece.row
    pieceCol = piece.col
    pieceSide = piece.side
    nearestPieces = getNearestPieces(piece)
    # ตาที่ต้องกินสำหรับหมากปกติ
    if not piece.isKing:
        movingFactor = -1 if pieceSide else 1
        enemies = list(filter(lambda a: a.side != piece.side and a.row == pieceRow + movingFactor and pieceCol - 1 <= a.col <= pieceCol + 1, nearestPieces))
        for enem in enemies:
            enemRow = enem.row
            enemCol = enem.col
            nextEnemiesFactor = 1 if enemCol > pieceCol else -1
            nextRow = enemRow + movingFactor
            nextCol = enemCol + nextEnemiesFactor
            isNextEnemies = list(filter(lambda a: a.row == nextRow and a.col == nextCol, pieces))
            if not isNextEnemies and 0 <= nextRow <= 7 and 0 <= nextCol <= 7:
                res.append({"piece": piece,"enemies": enem, "killingPos": (nextRow, nextCol)})

    else: # ตาที่ต้องกินสำหรับหมาก king
        enemies = list(filter(lambda a: a.side != piece.side, nearestPieces))
        for enem in enemies:
            enemRow = enem.row
            enemCol = enem.col
            dx = enemCol - pieceCol
            dy = enemRow - pieceRow
            if dx > 0 and dy > 0:
                nextRow = enemRow + 1
                nextCol = enemCol + 1
                if 0 <= nextRow <= 7 and 0 <= nextCol <= 7:
                    isNextPiece = list(filter(lambda a: a.row == nextRow and a.col == nextCol, pieces))
                    if not isNextPiece:
                        res.append({"piece": piece,"enemies": enem, "killingPos": (nextRow, nextCol)})
            elif dx > 0 and dy < 0:
                nextRow = enemRow - 1
                nextCol = enemCol + 1
                if 0 <= nextRow <= 7 and 0 <= nextCol <= 7:
                    isNextPiece = list(filter(lambda a: a.row == nextRow and a.col == nextCol, pieces))
                    if not isNextPiece:
                        res.append({"piece": piece,"enemies": enem, "killingPos": (nextRow, nextCol)})
            elif dx < 0 and dy > 0:
                nextRow = enemRow + 1
                nextCol = enemCol - 1
                if 0 <= nextRow <= 7 and 0 <= nextCol <= 7:
                    isNextPiece = list(filter(lambda a: a.row == nextRow and a.col == nextCol, pieces))
                    if not isNextPiece:
                        res.append({"piece": piece,"enemies": enem, "killingPos": (nextRow, nextCol)})
            elif dx < 0 and dy < 0:
                nextRow = enemRow - 1
                nextCol = enemCol - 1
                if 0 <= nextRow <= 7 and 0 <= nextCol <= 7:
                    isNextPiece = list(filter(lambda a: a.row == nextRow and a.col == nextCol, pieces))
                    if not isNextPiece:
                        res.append({"piece": piece,"enemies": enem, "killingPos": (nextRow, nextCol)})

    return res

def checkIsKing():
    for piece in pieces:
        pieceRow = piece.row
        pieceSide = piece.side
        isKingAreaRow = 0 if pieceSide else 7
        if pieceRow == isKingAreaRow:
            piece.isKing = True

def getDist(x1, y1, x2, y2):
    return ((x2 - x1)**2 + (y2 - y1)**2)**0.5

def getNearestPieces(piece):
    pieceRow = piece.row
    pieceCol = piece.col
    piecesInDiagonal = list(filter(lambda a: a.col - pieceCol == a.row - pieceRow or -(a.col - pieceCol) == a.row - pieceRow, pieces))

    directionPieces = []

    # แยกกลุ่มหมากในทิศทางต่างๆ สำหรับหมาก
    x_y = list(filter(lambda a: a.row > pieceRow and a.col > pieceCol, piecesInDiagonal))
    x_inverseY = list(filter(lambda a: a.row > pieceRow and a.col < pieceCol, piecesInDiagonal))
    inverseX_y = list(filter(lambda a: a.row < pieceRow and a.col > pieceCol, piecesInDiagonal))
    inverseX_inverseY = list(filter(lambda a: a.row < pieceRow and a.col < pieceCol, piecesInDiagonal))

    directionPieces.append(x_y)
    directionPieces.append(x_inverseY)
    directionPieces.append(inverseX_y)
    directionPieces.append(inverseX_inverseY)

    #หาตำแหน่งหมากที่ใกล้กับหมากที่เลือกในแต่ละทิศทาง
    nearPos = []
    for dirPiece in directionPieces:
        if dirPiece:
            dist = [getDist(pieceRow, pieceCol, a.row, a.col) for a in dirPiece]
            minIdx = dist.index(min(dist))
            nearPos.append(dirPiece[minIdx])

    return nearPos

def checkMoveAble(selectedPiece):
    pieceRow = selectedPiece.row
    pieceCol = selectedPiece.col
    pieceSide = selectedPiece.side
    pieceIsKing = selectedPiece.isKing
    pieceMoveFactor = -1 if pieceSide else 1
    piecesPos = [(a.row, a.col) for a in pieces]
    res = []

    if pieceIsKing:
        diagonalCellArr = list(filter(lambda a: a.col - pieceCol == a.row - pieceRow or -(a.col - pieceCol) == a.row - pieceRow, cells))
        diagonalCell = [(a.row, a.col) for a in diagonalCellArr]

        # แยกกลุ่มหมากในทิศทางต่างๆ สำหรับกระดาน
        x_y_cells = list(filter(lambda a: a[0] > pieceRow and a[1] > pieceCol, diagonalCell))
        x_inverseY_cells = list(filter(lambda a: a[0] > pieceRow and a[1] < pieceCol, diagonalCell))
        inverseX_y_cells = list(filter(lambda a: a[0] < pieceRow and a[1] > pieceCol, diagonalCell))
        inverseX_inverseY_cells = list(filter(lambda a: a[0] < pieceRow and a[1] < pieceCol, diagonalCell))

        #หาตำแหน่งหมากที่ใกล้กับหมากที่เลือกในแต่ละทิศทาง
        nearPos = getNearestPieces(selectedPiece)

        #หาค่าที่สามารถเดินได้จะอยู่ระหว่างหมากที่เลือกและค่าหมากที่ใกล้ที่สุด
        for nr in nearPos:
            nrRow = nr.row
            nrCol = nr.col
            dx = nrRow - pieceRow
            dy = nrCol - pieceCol
            if dx > 0 and dy > 0:
                x_y_cells = list(filter(lambda a: pieceRow < a[0] < nrRow and pieceCol < a[1] < nrCol , x_y_cells))
            elif dx > 0 and dy < 0:
                x_inverseY_cells = list(filter(lambda a: pieceRow < a[0] < nrRow and nrCol < a[1] < pieceCol , x_inverseY_cells))
            elif dx < 0 and dy > 0:
                inverseX_y_cells = list(filter(lambda a: nrRow < a[0] < pieceRow  and pieceCol < a[1] < nrCol , inverseX_y_cells))
            elif dx < 0 and dy < 0:
                inverseX_inverseY_cells = list(filter(lambda a: nrRow < a[0] < pieceRow and nrCol < a[1] < pieceCol , inverseX_inverseY_cells))
            
        res = x_y_cells + x_inverseY_cells + inverseX_y_cells + inverseX_inverseY_cells
    
    else:
        moveAbleAreaArr = list(filter(lambda a: 
            not (a.row, a.col) in piecesPos
            and a.active
            and pieceRow + pieceMoveFactor ==  a.row and pieceCol - 1  <= a.col <= pieceCol + 1
        ,cells))
        res = [(a.row, a.col) for a in moveAbleAreaArr]

    return res


def checkWinner(pieces):
    white_pieces = [p for p in pieces if p.side]
    black_pieces = [p for p in pieces if not p.side]
    
    if len(black_pieces) == 0:
        return "WHITE"
    if len(white_pieces) == 0:
        return "BLACK"
    return None

def draw_winner_screen(screen, winner_text):
    # 1. สร้างพื้นหลังมืดๆ โปร่งใส (Alpha)
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(180) # ความโปร่งใส 0-255
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    # 2. ตั้งค่า Font และข้อความ
    font = pygame.font.SysFont("Arial", 80, bold=True)
    
    # ใช้สีทอง (255, 215, 0) สำหรับผู้ชนะ
    title_surf = font.render(f"{winner_text} WINS!", True, (255, 215, 0))
    title_rect = title_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))

    screen.blit(title_surf, title_rect)



# 2. Loop หลักของเกม
while running:

    mousePos = pygame.mouse.get_pos()

    #หลังจากการเดินในแต่ละรอบต้องทำการเช็คว่าต้องกินไหม
    isAnemiseToKill =  checkKillingTurn()
    #หลังจากการเดินในแต่ละรอบต้องทำการเช็คว่าเป็น king ไหม
    checkIsKing()
                  
    # --- เช็ค Event (การกระทำของผู้เล่น) ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT: # ถ้ากดกากบาทปิดหน้าจอ
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # หาว่าคลิกที่หมากตัวไหน
                for piece in pieces:
                    dx = mousePos[0] - piece.pos[0]
                    dy = mousePos[1] - piece.pos[1]
                    distance = (dx**2 + dy**2)**0.5
                    if distance < piece.radius:
                        if piece.clicked:
                            #clear การเลือกหมากตัวอื่น
                            for pi in pieces:
                                pi.clicked = False
                            #จะต้องเป็น turn ของฝ่ายนั้นถึงจะเลือกได้
                            if piece.side == turn:
                                piece.clicked = False
                        else:
                            #clear การเลือกหมากตัวอื่น
                            for pi in pieces:
                                pi.clicked = False
                            #จะต้องเป็น turn ของฝ่ายนั้นถึงจะเลือกได้
                            if piece.side == turn:
                                piece.clicked = True 

                                    # เคลื่อนที่หมากตัวที่ทำการคลิกไปอีกที่
                clickedPiece = list(filter(lambda a: a.clicked == True, pieces))
                if clickedPiece:
                    piece = clickedPiece[0]
                    pieceRow = piece.row
                    pieceCol = piece.col
                    pieceSide = piece.side
                    mouseX = mousePos[0]
                    mouseY = mousePos[1]
                    #ตรวจสอบว่าตำแหน่ง mounse อยู่ในกรอบสี่เหลี่ยมที่ active ไหม
                    mouseInCell = list(filter(lambda a: a.pos[0] <= mouseX <= a.pos[0] + a.size and a.pos[1] <= mouseY <= a.pos[1] + a.size, cells))
                    if mouseInCell:
                        mouseCell = mouseInCell[0]
                        mouseCellRow = mouseCell.row
                        mouseCellCol = mouseCell.col
                        mouseCellCenter = mouseCell.cellCenter()

                        if not isAnemiseToKill:

                            moveAbleArea = checkMoveAble(piece)

                            #ตรวจว่าตำแหน่งที่ mouse click ไปนั้นอยู่ใน move able
                            if (mouseCellRow, mouseCellCol) in moveAbleArea:
                                turn = piece.move(mouseCellRow, mouseCellCol, mouseCellCenter, turn)
                                piece.clicked = False
                                    
                        else:
                            for mvTurn in isAnemiseToKill:
                                mvTurnRow = mvTurn['killingPos'][0]
                                mvTurnCol = mvTurn['killingPos'][1]
                                moveAblePiece = mvTurn['piece']
                                enemies = mvTurn['enemies']
                                if mvTurnRow == mouseCellRow and mvTurnCol == mouseCellCol and piece == moveAblePiece:
                                    preTurn = piece.move(mouseCellRow, mouseCellCol, mouseCellCenter, turn)
                                    pieces.remove(enemies)
                                    isAnemiseToKill.clear()
                                    isEnemiesToKill(piece)
                                    isAnemiseToKill = isEnemiesToKill(piece)
                                    if not isAnemiseToKill:
                                        turn = preTurn
                                        piece.clicked = False


    # --- การวาดภาพลงบนจอ (Drawing) ---
    screen.fill("white") # ล้างหน้าจอเป็นสีขาว

    stateTurn = f"Player {'1' if turn else '2'} Turn"
    textSurface = myFont.render(stateTurn, True, "black")
    screen.blit(textSurface, (0, 0))

    
    # --- ใน Game Loop (ส่วน Drawing) ---
    for row in range(ROWS):
        for col in range(COLS):
            
            idxReverse = 8*row + col
            #วาดกระดาน
            boardCell = cells[idxReverse]
            boardCell.show()

    for piece in pieces:
        piece.show()

    winner = checkWinner(pieces)
    if winner:
        draw_winner_screen(screen, f"Player {winner} You are WIN")


    pygame.display.flip() # อัปเดตหน้าจอให้แสดงผลล่าสุด
    clock.tick(60) # จำกัดความเร็วไว้ที่ 60 FPS (Frame Per Second)

pygame.quit()