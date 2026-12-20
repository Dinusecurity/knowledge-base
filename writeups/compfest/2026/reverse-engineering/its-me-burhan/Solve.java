import java.nio.charset.StandardCharsets;
import java.util.*;

/** Derives Burhan's instance password from the values deliberately exposed by the guild. */
public class Solve {
    static byte[] cat(byte[] a, byte[] b) { return p.a(a, b); }
    static byte[] sha(byte[] a) { return p.a(a); }

    static int rotateRight(int value, int amount, int bits) {
        int mask = (1 << bits) - 1;
        amount %= bits;
        return ((value >>> amount) | (value << (bits - amount))) & mask;
    }

    static int reverseBits(int value, int bits) {
        int result = 0;
        for (int i = 0; i < bits; i++)
            result = (result << 1) | ((value >>> i) & 1);
        return result;
    }

    static int invertGray(int gray) {
        int value = 0;
        for (; gray != 0; gray >>>= 1) value ^= gray;
        return value;
    }

    static int inverseOdd(int value, int modulus) {
        for (int candidate = 1; candidate < modulus; candidate += 2)
            if ((value * candidate) % modulus == 1) return candidate;
        throw new IllegalArgumentException("not invertible modulo " + modulus);
    }

    /** Inverse of p.a(kind, int[]), whose symbols live modulo radix. */
    static int[] invert(int kind, int[] target, int radix) {
        int n = target.length;
        int mask = radix - 1;
        int bits = Integer.numberOfTrailingZeros(radix);
        int[] answer = new int[n];

        switch (kind) {
            case 0: return target.clone();
            case 1:
                for (int i = 0; i < n; i++) answer[n - 1 - i] = target[i];
                break;
            case 2:
                for (int i = 0; i < n; i++) answer[i] = target[i] ^ mask;
                break;
            case 3:
                for (int i = 0; i < n; i++) answer[i] = reverseBits(target[i], bits);
                break;
            case 4:
                for (int i = 0; i < n; i++) answer[i] = invertGray(target[i]) & mask;
                break;
            case 5:
                for (int i = 0; i < n; i++) answer[i] = rotateRight(target[i], 1, bits);
                break;
            case 6:
                for (int i = 0; i < n; i++) answer[i] = rotateRight(target[i], 2, bits);
                break;
            case 7:
                for (int i = 0; i < n; i++) answer[i] = (target[i] - i) & mask;
                break;
            case 8: {
                int inverse = inverseOdd(7, radix);
                for (int i = 0; i < n; i++) answer[i] = (target[i] * inverse) & mask;
                break;
            }
            case 9: {
                int inverse = inverseOdd(3, radix);
                for (int i = 0; i < n; i++) answer[i] = (target[i] * inverse) & mask;
                break;
            }
            case 10:
                answer[0] = target[0];
                for (int i = 1; i < n; i++) answer[i] = target[i] ^ target[i - 1];
                break;
            case 11:
                for (int i = 0; i < n; i++) answer[(i + 2) % n] = target[i];
                break;
            case 12:
                answer[0] = target[0];
                for (int i = 1; i < n; i++) answer[i] = (target[i] - target[i - 1]) & mask;
                break;
            case 13:
                answer[0] = target[0];
                for (int i = 1; i < n; i++) answer[i] = (target[i] - answer[i - 1]) & mask;
                break;
            case 14: {
                int inverse = inverseOdd(3, radix);
                for (int i = 0; i < n; i++) answer[i] = ((target[i] - i) * inverse) & mask;
                break;
            }
            case 15:
                for (int i = 0; i < n; i++)
                    answer[n - 1 - i] = rotateRight(target[i], 1, bits);
                break;
            case 16: {
                int evenCount = (n + 1) / 2;
                for (int i = 0; i < evenCount; i++) answer[2 * i] = target[i];
                for (int i = evenCount; i < n; i++) answer[2 * (i - evenCount) + 1] = target[i];
                break;
            }
            case 17:
                for (int i = 0; i < n; i++) answer[(i + 1) % n] = target[i];
                break;
            default: throw new IllegalArgumentException("invalid int operation " + kind);
        }
        return answer;
    }

    /** Inverse of p.a(kind, byte[]).  Its primitive numbering differs from the int overload. */
    static byte[] invertBytes(int kind, byte[] target) {
        int[] unsigned = new int[target.length];
        for (int i = 0; i < target.length; i++) unsigned[i] = target[i] & 255;

        if (kind == 4) { // rotate each byte left by three bits
            int[] answer = new int[unsigned.length];
            for (int i = 0; i < answer.length; i++) answer[i] = rotateRight(unsigned[i], 3, 8);
            unsigned = answer;
        } else {
            // Equivalent operation number in the int pipeline.
            int[] mapping = {0, 1, 2, 3, -1, 4, 6, 7, 8, 10, 11, 9, 14, 15, 16, 17, 13, 12};
            unsigned = invert(mapping[kind], unsigned, 256);
        }

        byte[] answer = new byte[target.length];
        for (int i = 0; i < answer.length; i++) answer[i] = (byte) unsigned[i];
        return answer;
    }

    static int[] csvInts(String s) {
        String[] xs = s.split(",");
        int[] r = new int[xs.length];
        for (int i=0; i<xs.length; i++) r[i] = Integer.parseInt(xs[i]);
        return r;
    }

    public static void main(String[] args) {
        if (args.length != 3 && args.length != 9 && args.length != 10) {
            System.err.println("usage: Solve LEVEL COINS Q1COIN,...,Q18COIN [BATTLE_P ARCHIVE_P BATTLE_Q EXPORT_Q BATTLE_R ARCHIVE_R [SEALED_HEX]]");
            System.exit(1);
        }

        int level = Integer.parseInt(args[0]);
        int coins = Integer.parseInt(args[1]);
        int[] rewards = csvInts(args[2]);
        if (rewards.length != 18) throw new IllegalArgumentException("need exactly 18 quest coin rewards");

        long routeSeed = p.b(sha(cat(p.a(level), p.a(coins)))) % 4896L;
        int[] route = p.a(routeSeed, 18, 3);
        String hp = "Q" + (route[0]+1);
        String hq = hp + ">Q" + (route[1]+1);
        String hr = hq + ">Q" + (route[2]+1);
        System.out.println("route=" + hp + ",Q" + (route[1]+1) + ",Q" + (route[2]+1));

        if (args.length == 3) return;

        int battleP = Integer.parseInt(args[3]);
        byte[] archiveP = p.b(args[4]);
        int battleQ = Integer.parseInt(args[5]);
        byte[] exportQ = p.b(args[6]);
        int battleR = Integer.parseInt(args[7]);
        byte[] archiveR = p.b(args[8]);
        int finalCoins = coins + rewards[route[0]] + rewards[route[1]] + rewards[route[2]];

        byte[][] pieces = {
            p.a(level),
            p.a(coins),
            p.a(battleP),
            archiveP,
            p.a(battleQ),
            exportQ,
            p.a(battleR),
            archiveR,
            p.a(finalCoins)
        };

        byte[] joined = new byte[0];
        for (byte[] piece: pieces) joined = cat(joined, piece);
        long t = p.b(sha(joined)) % 17643225600L;
        int[] operations = p.a(t, 18, 9);

        long orderSeed = p.b(sha(cat(p.a(coins), p.a(level)))) % 362880L;
        int[] order = p.a(orderSeed, 9, 9);
        byte[] digest = sha(p.a(operations[0], pieces[order[0]]));
        for (int i=1; i<order.length; i++)
            digest = sha(cat(digest, p.a(operations[i], pieces[order[i]])));
        int[] target = p.a(digest, 16);

        int alphabetIndex = (int)(t % 32L);
        String alphabet = p.b(alphabetIndex);
        int[] indices = target;
        for (int i=operations.length-1; i>=0; i--)
            indices = invert(operations[i], indices, alphabet.length());

        StringBuilder password = new StringBuilder();
        for (int index: indices) password.append(alphabet.charAt(index));
        System.out.println("histories=" + hp + " | " + hq + " | " + hr);
        System.out.println("operations=" + Arrays.toString(operations));
        System.out.println("alphabet=" + alphabet + " unique=" + (alphabet.chars().distinct().count()==alphabet.length()));
        System.out.println("target=" + Arrays.toString(target));
        System.out.println("indices=" + Arrays.toString(indices));
        int[] check = indices.clone();
        for (int operation: operations) check = p.a(operation, check);
        System.out.println("forward_ok=" + Arrays.equals(check, target));
        System.out.println("password=" + password);
        if (args.length == 10) {
            byte[] clear = p.b(args[9]);
            for (int i=operations.length-1; i>=0; i--)
                clear = invertBytes(operations[i], clear);
            System.out.println("flag=" + new String(clear, StandardCharsets.UTF_8));
        }
    }
}
