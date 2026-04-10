# gestion des couleurs
ROUGE = (255,0,0)
ORANGE = (255,128,0)
JAUNE = (255,255,0)
VERT = (0,255,0)
CIANT = (0,255,255)
BLEU = (0,0,255)
VIOLET = (128,0,255)
ROSE = (255,0,255)
NOIR = (0,0,0)
BLANC = (255,255,255)
    
def pourcent(x, prc):
    """renvois le pourcentage d'une valeur x

    Args:
        x (int/float): valeur à modifier
        prc (int/float): pourcentage

    Returns:
        int/float: pourcentage de la valeur donnée
    """
    return x*prc/100

def xor(a,b):
    """ou exclusif entre deux valeurs booléenes

    Args:
        a (bool): valeur a
        b (bool): valeur b

    Returns:
        bool: a xor b
    """
    return (a or b) and not (a and b)

def affiche_dico(dic):
    """affiche un dictionnaire formaté dans la console

    Args:
        dic (dict): dictionnaire à afficher
    """
    dec = 0
    chaine = ""
    string1 = False
    string2 = False
    for l in str(dic):
        if l == "\"":
            string1 = not string1
        if l == "'":
            string2 = not string2
        if l in ["{","["] and not (string1 or string2):
            dec += 1
        elif l in ["}","]"] and not (string1 or string2):
            dec -= 1
            chaine += '\n' + '\t'*dec
        
        chaine += l
        
        if l in ["{","[",","] and not (string1 or string2):
            chaine += '\n' + '\t'*dec
    print(chaine)


def color_mixed(color1,color2,prc=(50,50)):
    """crée un mélange de deux couleurs

    Args:
        color1 (tuple[int,int,int]): première couleur
        color2 (tuple[int,int,int]): deuxième couleur
        prc (tuple, optional): pourcentage de présent de la première puis deuxième valeur, prc[0]+prc[1] = 1. Defaults to (50,50).

    Returns:
        tuple[int,int,int]: couleur mélangé
    """
    if prc[0] + prc[1] != 100:
        prc = (50,50)
    ncolor = [(color1[i]*prc[0]/100+color2[i]*prc[1]/100)//2 for i in range(3)]
    return tuple(ncolor)

def color_darken(color,darkenDegree):
    """assombris une couleur

    Args:
        color (tuple[int,int,int]): la couleur à assombrir
        darkenDegree (int): degrés d'obscurité

    Returns:
        tuple[int,int,int]: couleur assombrie
    """
    if color is None:
        return
    def darken(c):
        if c-darkenDegree <= 0 or c-darkenDegree >= 255:
            return 0
        else:
            return c-darkenDegree
    ncolor = [darken(c) for c in color]
    return tuple(ncolor)

def color_alpha(color,alphaPourcent):
    """transphorme une couleur rgb en couleur rgba avec le pourcentage de transparence donné

    Args:
        color (tuple[int,int,int]): couleur rgb
        alphaPourcent (int): pourcentage de transparence

    Returns:
        tuple[int,int,int,int]: couleur rgba
    """
    cl = list(color)
    cl.append(255 - int(pourcent(255,alphaPourcent)))
    return tuple(cl)

def in_rect(topleft,botomright,point):
    """renvois vrais si le point est dans le rectangle

    Args:
        topleft (tuple[int,int]): x, y du point en haut à gauche du rectange
        botomright (tuple[int,int]): x, y du point en bas à droite du rectangle
        point (tuple[int,int]): x, y du point à vérifier

    Returns:
        bool: si le point est dans le rectangle
    """
    return topleft[0] <= point[0] <= botomright[0] and topleft[1] <= point[1] <= botomright[1]

def in_cercle(O,point,rayon):
    """renvois vrais si le point est dans le cercle

    Args:
        O (tuple[int,int]): coordonée du centre du cercle
        point (tuple[int,int]): coordonée du point
        rayon (int/float): rayon du cercle

    Returns:
        bool: si le point est dans le cercle
    """
    return (O[0] - point[0])**2 + (O[1] - point[1])**2 <= rayon**2