package moves;

import ru.ifmo.se.pokemon.*;
//	Hits twice in one turn.
public final class DoubleKick extends PhysicalMove {
    public DoubleKick() {
        super();
        this.type = Type.FIGHTING;
        this.power = 30;
        this.accuracy = 1.0;
        this.priority = 0;
        this.hits = 2;
    }

    @Override public String describe() {
        return "применяет физическую атаку Double Kick";
    }
}
