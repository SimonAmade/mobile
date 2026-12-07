using System.Collections.Generic;
using UnityEngine;

namespace Samurai
{
    public enum Dir { down, left, right, up }

    [RequireComponent(typeof(Rigidbody2D), typeof(SpriteRenderer))]
    public class PlayerController : MonoBehaviour
    {
        public static PlayerController Instance;

        [Header("Déplacement")] public float speed = 4f;
        [Header("Combat")] public int attackDamage = 12;
        public float attackRange = 1.1f;
        public float spinRadius = 1.7f;
        public int maxHp = 120;
        [Range(1, 5)] public int tier = 1;

        public int Hp { get; private set; }
        public VirtualJoystick joystick;

        enum State { Idle, Walk, Attack, Spin, Hurt }
        State state = State.Idle;
        Dir facing = Dir.down;
        Dictionary<string, Sprite[]> anims;
        Rigidbody2D rb;
        SpriteRenderer sr;
        float frameTimer; int frame;
        Vector2 move, knock;
        bool wantAttack, wantSpin;
        float invuln;
        readonly HashSet<Slime> hitThisSwing = new HashSet<Slime>();

        static readonly Dictionary<State, float> Fps = new Dictionary<State, float>
            { { State.Idle, 6 }, { State.Walk, 12 }, { State.Attack, 16 }, { State.Spin, 20 }, { State.Hurt, 10 } };

        void Awake()
        {
            Instance = this;
            rb = GetComponent<Rigidbody2D>();
            sr = GetComponent<SpriteRenderer>();
            SamuraiAssets.SpriteMaterial = sr.sharedMaterial;
            Hp = maxHp;
            LoadTier();
        }

        void LoadTier() { anims = SamuraiAssets.Load("Samurai/T" + tier); }

        // Appelés par les boutons tactiles
        public void RequestAttack() { wantAttack = true; }
        public void RequestSpin() { wantSpin = true; }
        public void NextTier() { tier = tier % 5 + 1; LoadTier(); }

        void Update()
        {
            Vector2 input = GameInput.KeyboardMove();
            if (joystick != null && joystick.Value.sqrMagnitude > 0.01f) input = joystick.Value;
            if (input.sqrMagnitude > 1) input.Normalize();
            if (GameInput.AttackPressed()) wantAttack = true;
            if (GameInput.SpinPressed()) wantSpin = true;
            if (GameInput.NextTierPressed()) NextTier();
            invuln -= Time.deltaTime;

            bool busy = state == State.Attack || state == State.Spin || state == State.Hurt;
            if (!busy)
            {
                if (wantSpin) Begin(State.Spin);
                else if (wantAttack) Begin(State.Attack);
                else
                {
                    move = input;
                    if (input.sqrMagnitude > 0.04f)
                    {
                        facing = Mathf.Abs(input.x) > Mathf.Abs(input.y) ? (input.x > 0 ? Dir.right : Dir.left) : (input.y > 0 ? Dir.up : Dir.down);
                        if (state != State.Walk) Begin(State.Walk);
                    }
                    else if (state != State.Idle) Begin(State.Idle);
                }
            }
            wantAttack = wantSpin = false;
            Animate();
            sr.color = invuln > 0 && Mathf.Repeat(Time.time * 12, 1) < 0.5f ? new Color(1, 0.45f, 0.45f) : Color.white;
        }

        void Begin(State s)
        {
            state = s; frame = 0; frameTimer = 0; hitThisSwing.Clear();
            if (s == State.Attack || s == State.Spin) move = Vector2.zero;
        }

        string Key()
        {
            switch (state)
            {
                case State.Walk: return "walk_" + facing;
                case State.Attack: return "attack_" + facing;
                case State.Spin: return "spin_down";
                default: return "idle_" + facing;
            }
        }

        void Animate()
        {
            if (!anims.TryGetValue(Key(), out var frames)) return;
            frameTimer += Time.deltaTime * Fps[state];
            while (frameTimer >= 1)
            {
                frameTimer -= 1; frame++;
                OnFrame(frame);
                if (frame >= frames.Length)
                {
                    if (state == State.Attack || state == State.Spin || state == State.Hurt) { Begin(State.Idle); return; }
                    frame = 0;
                }
            }
            sr.sprite = frames[Mathf.Min(frame, frames.Length - 1)];
        }

        Vector2 FacingVec()
        {
            switch (facing)
            {
                case Dir.left: return Vector2.left;
                case Dir.right: return Vector2.right;
                case Dir.up: return Vector2.up;
                default: return Vector2.down;
            }
        }

        void OnFrame(int f)
        {
            int dmgBonus = (tier - 1) * 8;
            if (state == State.Attack)
            {
                if (f == 2) knock = FacingVec() * 3f;              // petite fente vers l'avant
                if (f == 3) HitArea((Vector2)transform.position + FacingVec() * 0.8f + Vector2.up * 0.3f, attackRange, attackDamage + dmgBonus, false);
            }
            else if (state == State.Spin && f >= 2 && f <= 8)
            {
                HitArea((Vector2)transform.position + Vector2.up * 0.3f, spinRadius + tier * 0.1f, Mathf.RoundToInt((attackDamage + dmgBonus) * 1.4f), true);
            }
        }

        void HitArea(Vector2 center, float radius, int dmg, bool spin)
        {
            foreach (var c in Physics2D.OverlapCircleAll(center, radius))
            {
                var s = c.GetComponentInParent<Slime>();
                if (s == null || hitThisSwing.Contains(s)) continue;
                hitThisSwing.Add(s);
                bool crit = Random.value < (spin ? 0.35f : 0.15f);
                int d = crit ? Mathf.RoundToInt(dmg * 1.8f) : dmg + Random.Range(-2, 3);
                s.TakeHit(d, crit, ((Vector2)s.transform.position - (Vector2)transform.position).normalized);
            }
        }

        public void TakeDamage(int dmg, Vector2 from)
        {
            if (invuln > 0) return;
            Hp = Mathf.Max(0, Hp - dmg);
            invuln = 1f;
            knock = ((Vector2)transform.position - from).normalized * 6f;
            DamageNumber.Spawn(transform.position + Vector3.up * 1.6f, dmg, false, true);
            if (Hp <= 0) Hp = maxHp; // démo : on ressuscite tout de suite
        }

        void FixedUpdate()
        {
            Vector2 v = (state == State.Walk ? move * speed : Vector2.zero) + knock;
            knock = Vector2.MoveTowards(knock, Vector2.zero, 30f * Time.fixedDeltaTime);
#if UNITY_6000_0_OR_NEWER
            rb.linearVelocity = v;
#else
            rb.velocity = v;
#endif
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = Color.cyan;
            Gizmos.DrawWireSphere(transform.position + Vector3.up * 0.3f, spinRadius);
        }
    }
}
