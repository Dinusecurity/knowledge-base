import java.lang.reflect.*;
import java.util.*;

public class LocalDump {
    static Object get(Object obj, String name) throws Exception {
        Field f = obj.getClass().getDeclaredField(name);
        f.setAccessible(true);
        return f.get(obj);
    }

    static int[] invert(int kind, int[] target, int radix) {
        int n = target.length;
        if (kind == 0) return target.clone();
        if (kind == 1) return p.a(1, target); // reversal is self-inverse
        int[] ans = new int[n];
        if (kind >= 2 && kind <= 5) {
            for (int j = 0; j < n; j++) {
                boolean found = false;
                for (int v = 0; v < radix; v++) {
                    int[] probe = new int[n];
                    probe[j] = v;
                    if (p.a(kind, probe)[j] == target[j]) {
                        ans[j] = v;
                        found = true;
                        break;
                    }
                }
                if (!found) throw new IllegalStateException("no inverse kind="+kind+" j="+j);
            }
            return ans;
        }
        if (kind == 6) {
            // This stage is a prefix sum modulo radix. Recover each next input
            // by keeping the already-recovered prefix and trying all symbols.
            for (int j = 0; j < n; j++) {
                boolean found = false;
                for (int v = 0; v < radix; v++) {
                    ans[j] = v;
                    if (p.a(6, ans)[j] == target[j]) {
                        found = true;
                        break;
                    }
                }
                if (!found) throw new IllegalStateException("no inverse prefix j="+j);
            }
            return ans;
        }
        throw new IllegalArgumentException("kind " + kind);
    }

    public static void main(String[] args) throws Exception {
        l cfg = l.c();
        long[] magic = (long[])get(cfg,"A");
        System.out.println("mods = " +
            (magic[28]^1769107145L)+", "+(magic[29]^1041026402L)+", "+
            (magic[30]^1256093989L)+", "+(magic[31]^1906541087L));
        for (String f : new String[]{"e","f","g","h","i","j","k","n","o","p","q","r","s","t","u","v","w","x","y"}) {
            Object v = get(cfg,f);
            if (v instanceof int[]) v = Arrays.toString((int[])v);
            System.out.println(f+" = "+v);
        }
        int x = (Integer)get(cfg,"x");
        int[] u = (int[])get(cfg,"u");
        int[] cur = ((int[])get(cfg,"y")).clone();
        String alphabet = p.b(x);
        System.out.println("alphabet = " + alphabet + " len="+alphabet.length());
        for (int i=u.length-1; i>=0; i--) cur = invert(u[i], cur, alphabet.length());
        StringBuilder pass = new StringBuilder();
        for (int i: cur) pass.append(alphabet.charAt(i));
        System.out.println("indices = "+Arrays.toString(cur));
        System.out.println("password = "+pass);
        System.out.println("valid = "+cfg.a(pass.toString()));
    }
}
