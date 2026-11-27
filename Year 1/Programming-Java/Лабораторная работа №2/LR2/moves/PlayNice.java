package moves;

import ru.ifmo.se.pokemon.*;
//	Lowers opponent's Attack. Always hits.
public final class PlayNice extends StatusMove {
    public PlayNice() {
        super();
        this.type = Type.NORMAL;
        this.power = 0;
        this.accuracy = 0;
    }

    @Override public void applyOppEffects(Pokemon p) {
        p.setMod(Stat.ATTACK, -1);
    }

    @Override public void applySelfEffects(Pokemon p) {
        this.hits = 1;
    }

    @Override public String describe() {
        return "применяет статусную атаку Play Nice";
    }
}
