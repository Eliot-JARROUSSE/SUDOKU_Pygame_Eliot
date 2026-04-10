import random
from re import I

class Sudoku:
    
    def __init__(self) -> None:
        self.__lignes = [[0 for _ in range(9)] for _ in range(9)] # rangement par lignes
        self.__colones = [[0 for _ in range(9)] for _ in range(9)] # rangement par colones
        self.__cases = [[0 for _ in range(9)] for _ in range(9)] # rangement par cases (3x3)
    
    def add_case(self,num,x,y,replace=False):
        """ajouter un valeur num à une case x,y

        Args:
            num(int): nouvelle valeur de la case [0,9]
            x(int): abscisse de la case
            y(int): ordonée de la case
            replace(bool): si faux, la case ne seras modifié que si l'ancienne valeur était 0 (case vide). default: False
        """
        if (not replace) and self.__lignes[y][x] != 0:
            return
        self.__lignes[y][x] = num
        self.__colones[x][y] = num
        Gcolone = x//3
        Gligne = y//3
        Pcolone = x%3
        Pligne = y%3
        self.__cases[Gcolone+Gligne*3][Pcolone+Pligne*3] = num
    
    def clear(self):
        """réinitialisation du Sudoku"""
        self.__lignes = [[0 for _ in range(9)] for _ in range(9)]
        self.__colones = [[0 for _ in range(9)] for _ in range(9)]
        self.__cases = [[0 for _ in range(9)] for _ in range(9)]

    def isOk(self,num,x,y):
        """Si il est possible de placer un nombre num dans la case x,y"""
        case = self.__cases[x//3+(y//3)*3]
        colone = self.__colones[x]
        ligne = self.__lignes[y]
        return not num in case+colone+ligne
    
    def isComplete(self):
        """Si le sudoku est complet (aucunes cases vides)"""
        return not len(list(filter(lambda x: 0 in x,self.__lignes)))

    def complete(self):
        """Permet de completer le sudoku

        Returns:
            bool: Vrais si a été modifié
        """
        def negative(mode,info):
            """méthode de recherche de solution négative
            (si aucuns autres placement possibles)
            et positive malgrès le nom
            (si aucunes autres valeurs possible)

            Args:
                mode(str): le mode de recherche (colone,ligne,case)
                info(variable):
                    si colone: info est la colone étudié (abscisse)
                    si ligne: info est la ligne étudié (ordonée)
                    si case: info est un tuple des coordoné de la case
            Returns:
                bool: Vrais si a été modifié
            """
            change = False
            if mode == "colone":
                sol = {} # valeur: (ligne, est_unique)
                unique = {} # valeur: ligne
                poss = list(range(1,10)) # aproximation des valeurs possibles
                y = 0
                for num in self.__colones[info]:
                    if not num:
                        i = []
                        for n in poss:
                            if self.isOk(n,info,y):
                                sol[n] = (y,not n in sol)
                                i.append((n,y))
                        if len(i) == 1: # si une seule valeur possible
                            unique[i[0][0]] = i[0][1]
                    else:
                        poss.remove(num)
                    y += 1
                for s in sol:
                    if sol[s][1]: # si la valeur n'est possible que sur une ligne
                        self.add_case(s,info,sol[s][0])
                        change = True
                for un in unique:
                    self.add_case(un,info,unique[un])
                    change = True
            elif mode == "ligne":
                sol = {} # valeur: (colone, est_unique)
                unique = {} # valeur: colone... suite similaire à "colone"
                poss = list(range(1,10))
                x = 0
                for num in self.__lignes[info]:
                    if not num:
                        i = []
                        for n in poss:
                            if self.isOk(n,x,info):
                                sol[n] = (x,not n in sol)
                                i.append((n,x))
                        if len(i) == 1:
                            unique[i[0][0]] = i[0][1]
                    else:
                        poss.remove(num)
                    x += 1
                for s in sol:
                    if sol[s][1]:
                        self.add_case(s,sol[s][0],info)
                        change = True
                for un in unique:
                    self.add_case(un,unique[un],info)
                    change = True
            elif mode == "case":
                sol = {}
                unique = {}
                poss = list(range(1,10))
                x,y = info
                Tx,Ty = x*3,y*3
                supX,supY = 0,0
                for num in self.__cases[x+y*3]:
                    if not num:
                        i = []
                        for n in poss:
                            if self.isOk(n,Tx+supX,Ty+supY):
                                sol[n] = ((Tx+supX,Ty+supY),not n in sol)
                                i.append((Tx+supX,Ty+supY))
                        if len(i) == 1:
                            unique[i[0][0]] = i[0][1]
                    else:
                        poss.remove(num)
                    supX += 1
                    supY += supX//3
                    supX %= 3
                for s in sol:
                    if sol[s][1]:
                        self.add_case(s,sol[s][0][0],sol[s][0][1])
                        change = True
                for un in unique:
                    self.add_case(un,unique[un][0],unique[un][1])
                    change = True
            return change
        ch = False
        for l in range(9): # toutes les lignes
            ch = ch or negative('ligne',l)
        for col in range(9): # toutes les colones
            ch = ch or negative('colone',col)
        for x in range(3):
            for y in range(3): # toutes les cases
                ch = ch or negative('case',(x,y))
        return ch
    
    def copy(self):
        """renvois un sudoku avec des valeurs identiques"""
        sd = Sudoku()
        for x in range(81):
            sd.add_case(self.getNum(x%9,x//9),x%9,x//9)
        return sd

    def isCompletable(self):
        """Si le sudolu est completable ou non
        /!\ méthode lourde /!\
        """
        sd = self.copy()
        ch = True
        while ch:
            ch = sd.complete() # si la fonction ne modifie plus rien, on s'arrête
        return sd.isComplete() # si il est complet alors le sudoku est completable

    def goodLine(self,y):
        """permer de créer une "bonne ligne" avec des valeurs aléatoires respectant les règles
        /!\ méthode imparfaite n'amenant pas toujours à un Sudoku complet et competable /!\
        """
        position = {} # colone : [valeurs possibles]
        possibilite = {}
        Toplaced = [i for i in range(1,10)] # valeurs non traitées
        Tochoose = [i for i in range(9)]
        change = True
        def placeCase(case,num):
            self.add_case(num,case[0],case[1])
            Toplaced.remove(num)
            Tochoose.remove(case[0])
            posi = position.pop(case[0],[])
            for v in posi:
                possibilite[v].remove(case[0])
            poss = possibilite.pop(num,[])
            for c in poss:
                position[c].remove(num)
        
        
        while len(Toplaced): # pour chaques cases de la ligne (au maximum)
            
            
            change = False
            
            # pour chaques cases de la ligne
            for c in Tochoose:
                # liste des valeur possibles pour la colone
                poss = [num for num in Toplaced if self.isOk(num,c,y)] # ensemble des valeur possibles
                if len(poss) == 1: # résolution négative
                    placeCase((c,y),poss[0])
                    change = True
                    break
                else: # si plusieurs valeur possibles
                    if position.get(c,None) is None:
                        position[c] = poss
                        for v in poss:
                            p = possibilite.get(v,[])
                            p.append(c)
                            possibilite[v] = p
                    # la valeur a la colone possible
            
            
            # pour chaques valeurs
            for v in Toplaced:
                if v in possibilite and len(possibilite[v]) == 1: # résolution positive
                    placeCase((possibilite[v][0],y),v)
                    change = True
                    break
            
            
            if not change: # première case choisie
                test = False
                i = 0
                while not test:
                    if len(Tochoose)-1 < i:
                        return
                    c = Tochoose[i]
                    if len(position[c]):
                        nm = list(filter(lambda x: x in Toplaced, position[c]))
                        random.shuffle(nm)
                        placeCase((c,y),nm[0])
                        test = True
                    i += 1

    def getNum(self,x,y):
        return self.__lignes[y][x]

    def create_grille(self):
        """permet de créer une grille de sudoku par la répétition des situation favorables"""
        """coord = [(x//9,x%9) for x in range(81)]  # Très très peut efficace
        chiffres = list(range(1,10))
        i = 0
        count = 0
        while not self.isComplete():# and i < 70:
            random.shuffle(coord)
            random.shuffle(chiffres)
            for num in chiffres:
                if self.isOk(num,coord[0][0],coord[0][1]) and not self.complete():
                    self.add_case(num,coord[0][0],coord[0][1])
                    coord.pop(0)
                    count = 0
                    break
                elif not self.complete():
                    count += 1
                    coord = [(x//9,x%9) for x in range(81)]
                    chiffres = list(range(1,10))
            if count == 9:
                self.clear()
            i += 1
        """
        self.clear()
        while not self.isComplete():
            self.clear()
            for l in range(9):
                self.goodLine(l)
    
    def challenge(self,level=2):
        """crée une grille puis la vide d'un nombre de cases dépendant du level"""
        self.create_grille()
        levels = [0,20,35,40,45]
        for _ in range(levels[level-1]):
            cpt = 0
            ligne = random.randint(1,9)
            col = random.randint(1,9)
            num = 0
            test = True
            while cpt <= 100 and test: # tant qu'on auras pas atteind le nombre de case à enlever ou que la boucle auras tourné 100 fois
                ligne = random.randint(0,8)
                col = random.randint(0,8)
                num = self.getNum(col,ligne)
                if not num: continue
                self.add_case(0,col,ligne,True)
                cpt += 1
                if not self.isCompletable(): # si il n'existe pas de solutions unique au sudoku on réajoute la valeur enlevé
                    self.add_case(num,col,ligne)
                else:
                    test = False
                
    
    def __str__(self) -> str:
        tot = "\n╔═══╤═══╤═══╦═══╤═══╤═══╦═══╤═══╤═══╗\n"
        i = 1
        for l in self.__lignes:
            lstr = str(l)
            if not (i % 3):
                sep = '╠═══╪═══╪═══╬═══╪═══╪═══╬═══╪═══╪═══╣'
            else:
                sep = "╟───┼───┼───╫───┼───┼───╫───┼───┼───╢"
            lstr = lstr.replace("0"," ").replace(", ","│").replace("[","│").replace("]","│")
            lstr = '║' + lstr[1:6] + '║' + lstr[7:12] + '║' + lstr[13:-1] + '║'
            lstr = lstr.replace(" ","   ").replace("1"," 1 ").replace("2"," 2 ").replace("3"," 3 ").replace("4"," 4 ")
            lstr = lstr.replace("5"," 5 ").replace("6"," 6 ").replace("7"," 7 ").replace("8"," 8 ").replace("9"," 9 ")
            tot += lstr+"\n"
            i += 1
            if i != 10:
                tot += sep + "\n"
        tot += "╚═══╧═══╧═══╩═══╧═══╧═══╩═══╧═══╧═══╝\n"
        return tot

if __name__ == "__main__":
    import time
    sdk = Sudoku()
    sdk.goodLine(0)
    tt = 0
    for _ in range(1):
        t1 = time.time()
        sdk.challenge(level=5)
        t2 = time.time()
        tt += (t2-t1)
    print(sdk,tt)