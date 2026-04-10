# -*- coding: Utf-8 -*-
'''
    # Chapitre 3 - Exercice 3 
    =============================================

    ### Proffesseur :

        *  Mr Stéphanoni

    ### Author :

        *  Eliot Jarrousse

    ### Theme :

        *  Structure de données
          1. Liste
          2. File
          3. Pile
'''

def index_traitment(index: int, lenght) -> int:
    if not (-lenght <= index < lenght):
        raise IndexError("L'index donné est trop grand ou trop petit")
    if index < 0 : 
        return -index-1
    else : 
        return -(index - lenght)-1

class maille :
    """
    Maillon contenant un élément et sa suite
    """
    def __init__(self, element, suite) -> None:
        self.element = element
        self.suite = suite
    
    def __getitem__(self, index) :
        if index == 0 :
            return self.element
        elif index == 1 :
            return self.suite
        else :
            raise ValueError("index doit être 0 ou 1")

    def __setitem__(self, index, element) :
        if index == 0 :
            self.element = element
        elif index == 1 :
            self.suite = element
        else :
            raise ValueError("index doit être 0 ou 1")

    def __str__(self) -> str :
        return f"({self.element} - {self.suite})"


class n_Liste : 
    def __init__( self, *elements) -> None :
        self.__Liste = None
        for e in elements:
            self.append(e)


    def listeVide(self) -> None :
        """Vide entièrement la liste
        """
        self.__Liste = None


    def isVide(self) -> bool :
        """Retourne vrais SI la liste est vide SINON retourne faux

        Returns:
            bool: True/False

        Exemples:
            soit l1 => []
              l1.isVide() return : True
            soit l1 => [quelque chose]
              l1.isVide() return : False
        """
        return self.__Liste == None


    def append( self, Element ) -> None :
        """ajoute l'élement Element en tête de la liste

        Args:
            Element (Any) : L'élement ajouté en tête de liste
        
        Exemples:
            soit l1 => [2, Manger, True]
            et l2 => [ceci, est une liste]
              l1.append( l2 )
              l1 : [[ceci, est une liste], 2, Manger, True]
        """
        self.__Liste = maille(Element, self.__Liste)


    def reverse( self ) -> None :
        """renverse les indexes de la liste

        Exemples:
            soit l1 => [2, Manger, True]
              l1.reverse()
              l1 : [True, Manger, 2]
        """
        curs = self.__Liste
        self.listeVide()
        while curs :
            self.append(curs[0])
            curs = curs[1]


    

    def Ajout0( self, Element ) -> None :
        """ajoute l'élement Element en queue de la liste

        Args:
            Element (Any) : L'élement ajouté en tête de liste

        Exemples:
            soit l1 => [2, Manger, True]
            et l2 => [ceci, est une liste]
              l1.Ajout0( l2 )
              l1 : [[ceci, est une liste], 2, Manger, True]
        """
        self.insert(0, Element)


    def insert( self, indice, element ) -> None :
        """insère l'élément à l'indice donnée

        si l'indice est égal à la longeur de la liste, ajoute l'élément en fin de liste

        Args:
            indice (int): indice du nouvel élément
            element (any): élément en question

        Raises:
            TypeError: indice doit être de type int
            IndexError: L'index donné est trop grand ou trop petit

        Exemples:
            soit liste => [2, Manger, True]
              liste.insert(2, 'blabla')
              liste : [2, Manger, blabla, True]
        """
        length = len(self)
        if not isinstance(indice, int) :
            raise TypeError(f"indice({type(indice)}) doit être de type <class 'int'>")
        elif not (-length <= indice < length):
            if indice == length:
                return self.append(element)
            raise IndexError("L'index donné est trop grand ou trop petit")
        if indice < 0:
            indice += 1
        curs = self.maillon(indice)
        curs[1] = maille(element, curs[1])


    def replace( self, index, element ) :
        if not isinstance(index, int) :
            raise TypeError(f"indice({type(index)}) doit être de type <class 'int'>")
        elif -len(self) >= index > len(self):
            raise IndexError("L'index donné est trop grand ou trop petit")
        
        if index < 0:
            index += 1
        curs = self.maillon(index-1)
        suite = self.maillon(index+1)
        curs[1] = maille( element, suite )


    def supprElement( self, indice ) :
        
        if self.isVide() : raise IndexError("La liste est vide")

        
        indice = index_traitment(indice, len(self))
        
        ret = self.maillon(indice)
        suivant = ret.suite
        if indice != len(self)-1:
            precedent = self.maillon(indice+1)
            precedent.suite = suivant
            return ret
        else:
            self.__Liste = suivant
            return ret.element

    def copy( self ) :
        """Copie la liste et la renvois
        (utilise Ajout0, peut optimisé)

        Returns:
            n_Liste: la liste copié
        
        Exemples:
            soit l1 => [2, Manger, True]
              l2 = l1.copy()
              l1.supprAuDébut()
            l1 : [Manger, True]
            l2 : [2, Manger, True]
        """
        curs = self.__Liste
        ret = n_Liste()
        while curs :
            ret.Ajout0(curs[0])
            curs = curs[1]
        return ret
    
    def element( self, index : int ) :
        """Trouve l'element de la liste à l'index donné

        Args:
            index (Int): entier positif ou négatif

        Raises:
            IndexError: Si index est superieur ou égal à la longueur de la liste

        Returns:
            any: L'element de la liste

        Exemples:
            soit n_liste => [2, Manger, True]
              n_liste.element(1) return : Manger
              n_liste.element(-1) return : True
              n_liste.element(3) return : IndexError; l'index donné est trop grand ou trop petit
        """
        index = index_traitment(index, len(self))
        index = len(self) - index -1
        curs = self.__Liste
        for _ in range(index) :
            curs = curs[1]
        return curs[0]

    def maillon( self, index ) :
        """Trouve l'element de la liste à l'index donné

        Args:
            index (Int): entier positif ou négatif

        Raises:
            IndexError: Si index est superieur ou égal à la longueur de la liste

        Returns:
            any: L'element de la liste

        Exemples:
            soit n_liste => [2, Manger, True]
              n_liste.element(1) return : (Manger - (True - None))
              n_liste.element(-1) return : (True - None)
              n_liste.element(3) return : IndexError; l'index donné est trop grand ou trop petit
        """
        index = index_traitment(index, len(self))

        curs = self.__Liste
        for _ in range(index) :
            curs = curs[1]
        return curs

    def slice( self, début = 0, fin = 0 ) :
        retListe = n_Liste()
        
        if début < 0 : début += len(self)
        if fin <= 0 : fin += len(self)

        c = 0
        for e in self :
            if début <= c < fin:
                retListe.append(e)
        return retListe

    def __getitem__( self, i : int ) :
        if isinstance(i,slice) :
            return self.slice(i.start,i.stop)
        elif isinstance(i,int) :
            return self.element(i)
        else :
            raise TypeError(f"l'item ({type(i)}) doit être de type <class 'slice'> ou <class 'int'>")

    def __setitem__( self, i, element ) :
        if isinstance(i,slice) :
            if i.start > i.stop:
                self[i.stop:i.start] = element
                return
            lenght = len(self)
            
            start = index_traitment(i.start, lenght)
            stop = index_traitment(i.stop, lenght)

            print(start,stop,'slice')
            for _ in range(start,stop) :
                self.supprElement(start)
            self.insert(start,element)

        elif isinstance(i,int) :
            self.supprElement(i)
            self.insert(i,element)
        else :
            raise TypeError(f"l'item ({type(i)}) doit être de type <class 'slice'> ou <class 'int'>")

    def __iter__(self):
        self.n = 0
        return self

    def __next__(self):
        if self.n < len(self):
            result = self[self.n]
            self.n += 1
            return result
        else:
            raise StopIteration

    def __str__(self) -> str :
        curs = self.__Liste
        ret = "]"
        while curs :
            ret = str(curs[0])+ret
            curs = curs[1]
            if curs :
                ret = ", "+ret
        return "["+ret

    def __len__(self) -> int :
        curs = self.__Liste
        compt = 0
        while curs :
            compt += 1
            curs = curs[1]
        return compt


class Pile:
    def __init__( self ) -> None :
        self.__Pile = n_Liste()

    def isVide( self ) -> bool :
        return not len(self.__Pile)

    def push( self, element ) -> None :
        self.__Pile.append( element )

    def pop( self ) :
        if self.isVide() : raise IndexError("La liste est vide")
        ret = self.__Pile[0]
        self.__Pile.supprElement(0)
        return ret

    def sommet( self ) :
        return self.__Pile[0]

    def __len__( self ) -> int :
        compt = 0
        nPile = Pile()
        while not self.isVide() :
            e = self.pop()
            nPile.push(e)
            compt += 1
        while not nPile.isVide() :
            e = nPile.pop()
            self.push(e)
        return compt

    def __str__( self ) -> str :
        ch = "P#["
        nPile = Pile()
        while  not self.isVide() :
            e = self.pop()
            nPile.push(e)
            ch += str(e)
            if  not self.isVide():
                ch += ", "
        while not nPile.isVide():
            e = nPile.pop()
            self.push(e)
        return ch+']'

    def max( self ) :
        max = self.sommet()
        nPile = Pile()
        while not self.isVide() :
            e = self.pop()
            if e > max :
                max = e
            nPile.push(e)
        while not nPile.isVide() :
            e = nPile.pop()
            self.push(e)
        return max

class File:
    def __init__( self ) -> None :
        self.__PileEntry = Pile()
        self.__PileOut = Pile()

    def isVide( self ) -> bool :
        return not (len(self.__PileEntry) or len(self.__PileOut))

    def push( self, element ) -> None :
        self.__PileEntry.push(element)

    def pop( self ) :
        if self.isVide() : raise IndexError("La liste est vide")
        if len(self.__PileOut) :
            return self.__PileOut.pop()
        else :
            while len(self.__PileEntry) :
                self.__PileOut.push(self.__PileEntry.pop())
            return self.__PileOut.pop()

    def copy( self ) :
        nFile = File()
        retFile = File()
        while not self.isVide() :
            e = self.pop()
            nFile.push(e)
            retFile.push(e)
        while not nFile.isVide() :
            self.push(nFile.pop())
        return retFile

    def __getitem__( self, index ) : 
        if isinstance(index, slice) :
            return self.__slice__(index.start,index.stop)
        compt = 0
        nFile = File()
        if index < 0 : index = len(self) + index
        if index >= len(self) : raise IndexError("L'index donné est trop grand ou trop petit")
        while not self.isVide() :
            e = self.pop()
            nFile.push(e)
            if compt == index :
                element = e
            compt += 1
        while not nFile.isVide() :
            self.push(nFile.pop())
        return element

    def __len__( self ) -> int :
        compt = 0
        nFile = File()
        while not self.isVide() :
            e = self.pop()
            nFile.push(e)
            compt += 1
        while not nFile.isVide() :
            self.push(nFile.pop())
        return compt

    def slice( self, début = 0, fin = 0 ) :
        file = self.copy()

        if début < 0 : début += len(self)
        if fin <= 0 : fin += len(self)

        nFile = File()
        c = 0
        while not file.isVide() :
            e = file.pop()
            if début <= c < fin :
                nFile.push(e)
            c += 1
        while not nFile.isVide() :
            file.push(nFile.pop())
        return file

    def __str__( self ) -> str :
        ch = ']>>'
        nFile = File()
        while not self.isVide() :
            e = self.pop()
            nFile.push(e)
            ch = str(e) + ch
            if  not self.isVide():
                ch = ", "+ch
        while not nFile.isVide() :
            self.push(nFile.pop())
        return "F#>>["+ch

    def max( self ) :
        max = self[0],0
        nFile = File()
        c = 0
        while not self.isVide() :
            e = self.pop()
            if e > max[0] :
                max = e,c
            c += 1
            nFile.push(e)
        while not nFile.isVide() :
            e = nFile.pop()
            self.push(e)
        return max

if __name__ == "__main__":
    pile = Pile()
    pile.push(1)
    pile.push(2)
    pile.push(5)
    pile.push(-1)
    print(pile)
    print(pile.max(),"max pile")
    print(pile.pop(),"pop pile")
    print(pile.sommet(),"sommet pile")
    
    file = File()
    file.push(1)
    file.push(2)
    file.push(5)
    file.push(-1)
    print(file)
    print(file.max(),"max file")
    print(file.pop(),"pop file")
    
    
    liste = n_Liste(1,2,3,4,5)
    print(liste)
    liste.Ajout0('blabla')
    print("ajout de blabla à l'indice 0 :")
    print(liste)
    print("remplacement des indices 0 et 2 par huhu :")
    liste[2:-1] = "huhu"
    print(liste)
    print("dernier élément de la liste :")
    print(liste[-1])
    print(liste)