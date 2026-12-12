package moves;

import ru.ifmo.se.pokemon.*;
//	User attacks first.	
public final class AquaJet extends PhysicalMove {
    public AquaJet() {
        super();
        this.type = Type.WATER;
        this.power = 40;
        this.accuracy = 1.0;
        this.priority = 1;
        this.hits = 1;
    }

    @Override 
    public String describe() {
        return "применяет физическую атаку Aqua Jet";
    }
}
