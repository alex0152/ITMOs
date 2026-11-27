package moves;

import ru.ifmo.se.pokemon.*;
//	May paralyze opponent.
public final class BodySlam extends PhysicalMove {
    public BodySlam() {
        super();
        this.type = Type.NORMAL;
        this.power = 85;
        this.accuracy = 1.0;
    }

    @Override public void applyOppEffects(Pokemon p) {
        if (Math.random() < 0.3) {
            Effect.paralyze(p);
        }
    }
    
    @Override public String describe() {
        return "применяет физическую атаку Body Slam";
    }
}
