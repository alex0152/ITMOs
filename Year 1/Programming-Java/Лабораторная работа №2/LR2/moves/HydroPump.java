package moves;

import ru.ifmo.se.pokemon.*;
// Don't have effects	
public final class HydroPump extends SpecialMove {
    public HydroPump() {
        super();
        this.type = Type.WATER;
        this.power = 110;
        this.accuracy = 0.8;
    }

    @Override public String describe() {
        return "применяет специальную атаку Hydro Pump";
    }
}
