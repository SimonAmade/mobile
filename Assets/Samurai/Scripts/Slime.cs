using UnityEngine;

namespace Samurai
{
    [RequireComponent(typeof(Rigidbody2D))]
    public class Slime : MonoBehaviour
    {
        public int maxHp = 40;
        public float speed = 1.4f, chaseRange = 4.5f, respawnDelay = 6f;
        public int contactDamage = 6;

        int hp; Vector2 home, wander, knock;
        float flash, think, bounceT, deadTimer, hitCooldown;
        bool dead;
        Rigidbody2D rb; SpriteRenderer sr; Collider2D col;
        Sprite[] idle, white;

        void Awake()
        {
            rb = GetComponent<Rigidbody2D>(); sr = GetComponent<SpriteRenderer>(); col = GetComponent<Collider2D>();
            var fx = SamuraiAssets.Load("Samurai/FX");
            idle = fx["slime"]; white = fx["slimeflash"];
            home = transform.position; hp = maxHp; bounceT = Random.value * 4;
        }

        void Update()
        {
            if (dead)
            {
                deadTimer -= Time.deltaTime;
                if (deadTimer <= 0) Respawn();
                return;
            }
            bounceT += Time.deltaTime * 7f;
            int f = (int)bounceT % idle.Length;
            flash -= Time.deltaTime; hitCooldown -= Time.deltaTime;
            sr.sprite = flash > 0 ? white[f] : idle[f];

            var p = PlayerController.Instance;
            think -= Time.deltaTime;
            if (p != null && Vector2.Distance(p.transform.position, transform.position) < chaseRange)
                wander = ((Vector2)p.transform.position - (Vector2)transform.position).normalized;
            else if (think <= 0)
            {
                think = Random.Range(1.5f, 3f);
                wander = Random.value < 0.4f ? Vector2.zero : (home + Random.insideUnitCircle * 2.5f - (Vector2)transform.position).normalized;
            }
            if (p != null && hitCooldown <= 0 && Vector2.Distance(p.transform.position, transform.position) < 0.6f)
            {
                hitCooldown = 1f;
                p.TakeDamage(contactDamage, transform.position);
            }
        }

        void FixedUpdate()
        {
            if (dead) return;
            // les slimes avancent par petits bonds
            float hop = Mathf.Max(0, Mathf.Sin(bounceT * Mathf.PI / 2f));
            Vector2 v = wander * speed * hop * 1.6f + knock;
            knock = Vector2.MoveTowards(knock, Vector2.zero, 25f * Time.fixedDeltaTime);
#if UNITY_6000_0_OR_NEWER
            rb.linearVelocity = v;
#else
            rb.velocity = v;
#endif
        }

        public void TakeHit(int dmg, bool crit, Vector2 dir)
        {
            if (dead) return;
            hp -= dmg; flash = 0.12f; knock = dir * 7f;
            DamageNumber.Spawn(transform.position + Vector3.up * 1.0f, dmg, crit, false);
            if (hp <= 0) Die();
        }

        void Die()
        {
            dead = true; deadTimer = respawnDelay;
            Poof.Spawn(transform.position);
            sr.enabled = false; col.enabled = false;
            foreach (var r in GetComponentsInChildren<SpriteRenderer>()) r.enabled = false;
#if UNITY_6000_0_OR_NEWER
            rb.linearVelocity = Vector2.zero;
#else
            rb.velocity = Vector2.zero;
#endif
        }

        void Respawn()
        {
            dead = false; hp = maxHp; transform.position = home;
            foreach (var r in GetComponentsInChildren<SpriteRenderer>()) r.enabled = true;
            col.enabled = true;
            Poof.Spawn(transform.position);
        }
    }
}
